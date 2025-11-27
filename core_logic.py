
import os
import time
from tqdm import tqdm
import jsonlines
import torch # Required for BitsAndBytesConfig in utils.model
import mlflow
from dotenv import load_dotenv

# LlamaIndex core components
from llama_index.core import VectorStoreIndex, Settings
from llama_index.core.callbacks import CallbackManager, TokenCountingHandler, LlamaDebugHandler
from llama_index.postprocessor.flag_embedding_reranker import FlagEmbeddingReranker
from llama_index.core.vector_stores import (
    MetadataFilters,
    MetadataFilter,
    FilterOperator
)
from llama_index.core.postprocessor import KeywordNodePostprocessor # Added for nodeExaminedNodePositive

# Custom local modules
from utils.JsonTextReader import JsonTextReader
from utils.model import LLMModel
from utils.cancer_config import get_cancer_specific_config
# Dynamically imported prompt modules (will be imported within get_prompt_module)
# from prompt.histology import PromptHistology
# from prompt.gradeP import PromptGradeP
# from prompt.casiteLaterality import promptCasiteLaterality
# from prompt.nodeExaminedNodePositive import promptNodeExaminedNodePositive
# from prompt.pathTNM import promptPathTNM


def get_prompt_module(task_name: str, cancer_type: str):
    """Dynamically imports and instantiates the correct prompt module for the given task."""
    if task_name == 'histology':
        from prompt.histology import PromptHistology
        return PromptHistology(cancer_type)
    elif task_name == 'gradeP':
        from prompt.gradeP import PromptGradeP
        return PromptGradeP(cancer_type)
    elif task_name == 'casiteLaterality':
        from prompt.casiteLaterality import promptCasiteLaterality
        return promptCasiteLaterality(cancer_type)
    elif task_name == 'nodeExaminedNodePositive':
        from prompt.nodeExaminedNodePositive import promptNodeExaminedNodePositive
        return promptNodeExaminedNodePositive(cancer_type)
    elif task_name == 'pathTNM':
        from prompt.pathTNM import promptPathTNM
        return promptPathTNM(cancer_type)
    else:
        raise ValueError(f"Unknown task: {task_name}")


def run_extraction_task(
    task_name: str,
    cancer_type: str,
    patient_data: list,
    model_name: str,
    llm_model: LLMModel,
    reranker: FlagEmbeddingReranker | None,
    use_reranker: bool,
    top_k: int,
    is_api_call: bool = False
):

    print(f"--- Starting Task: {task_name} ---")
    print(f"Config: model={model_name}, reranker={use_reranker}, top_k={top_k}")

    # 2. Load Prompts and Pydantic Models
    prompt_module = get_prompt_module(task_name, cancer_type)
    query = prompt_module.getQuery()
    
    field_map = {}
    RegistryOutput = None 
    
    reader = JsonTextReader(cancer_type)
    
    # Get cancer-specific default values
    cancer_config = get_cancer_specific_config(task_name, cancer_type)
    
    if task_name == 'casiteLaterality':
        field_map = {'CASITE': ('primary site', cancer_config['CASITE']), 
                     'LATERALITY': ('laterality', cancer_config['LATERALITY'])}
        RegistryOutput = reader.make_registry_output_model(**{'primary site': 'primary site', 'laterality': 'laterality'})
    elif task_name == 'histology':
        field_map = {'HISTOLOGY': ('histology', cancer_config['HISTOLOGY'])}
        RegistryOutput = reader.make_registry_output_model(**{'histology': 'histology'})
        reader.setValidCodesAndCode_andKeywords(
            valid_codes=prompt_module.valid_codes,
            code_and_keywords=prompt_module.code_and_keywords
        )
    elif task_name == 'gradeP':
        field_map = {'GRADE_P': ('grade pathological', cancer_config['GRADE_P'])}
        RegistryOutput = reader.make_registry_output_model(**{'grade pathological': 'grade pathological'})
    elif task_name == 'nodeExaminedNodePositive':
        field_map = {'NODE_EXAMINED': ('regional lymph nodes examined', cancer_config['NODE_EXAMINED']), 
                     'NODE_POSITIVE': ('regional lymph nodes positive', cancer_config['NODE_POSITIVE'])}
        RegistryOutput = reader.make_registry_output_model(**{'regional lymph nodes examined': 'regional lymph nodes examined', 
                                                              'regional lymph nodes positive': 'regional lymph nodes positive'})
    elif task_name == 'pathTNM':
        field_map = {'PATH_T': ('pathologic T', cancer_config['PATH_T']), 
                     'PATH_N': ('pathologic N', cancer_config['PATH_N']), 
                     'PATH_M': ('pathologic M', cancer_config['PATH_M'])}
        RegistryOutput = reader.make_registry_output_model(**{'pathologic T': 'pathologic T', 
                                                              'pathologic N': 'pathologic N', 
                                                              'pathologic M': 'pathologic M'})
    
    if RegistryOutput is None:
        raise ValueError(f"RegistryOutput could not be determined for task: {task_name}")

    # 3. Models are now passed in as arguments
    
    # 4. Load Data
    fields = list(field_map.keys())
    patients_docs = reader.loadData(patient_data)
    if is_api_call:
        patients_label = {}
    else:
        patients_label = reader.loadReportCol(patient_data, fields)
    
    # 5. Initialize variables for metrics and results
    patients_predict = {}
    total_exec_time = 0
    total_prompt_tokens = 0
    total_completion_tokens = 0

    # 6. Main processing loop for each patient
    for patient_id, docs in tqdm(patients_docs.items(), desc=f"Processing Patients for {task_name}"):
        llm_model.token_counter.reset_counts()
        patients_predict[patient_id] = {}

        index = VectorStoreIndex.from_documents(docs)
        
        query_engine_args = {
            "output_cls": RegistryOutput,
            "response_mode": "compact"
        }


        if use_reranker:
            query_engine_args["similarity_top_k"] = top_k * 2
        else:
            query_engine_args["similarity_top_k"] = top_k


        query_engine = index.as_query_engine(**query_engine_args)

        start_time = time.time()
        try:
            response = query_engine.query(query).response
        except Exception:
            field_names = RegistryOutput.model_fields.keys()
            na_dict = {f: "NA" for f in field_names}
            response = RegistryOutput(**na_dict).model_dump()
        end_time = time.time()
        
        total_exec_time += (end_time - start_time)
        total_prompt_tokens += llm_model.token_counter.prompt_llm_token_count
        total_completion_tokens += llm_model.token_counter.completion_llm_token_count

        patients_predict = reader.post_process_fields(
            id=patient_id,
            generated=response,
            patients_predict=patients_predict,
            patients_label=patients_label,
            response=response,
            top_k=top_k,
            think_text='NA',
            field_map=field_map,
            is_need_def=False
        )

        check_na = any(patients_predict[patient_id].get(key, 'NA') == 'NA' for key in fields)
        if check_na:
            registry_item_1 = getattr(prompt_module, "registryItem1", None)
            registry_item_2 = getattr(prompt_module, "registryItem2", None)
            registry_item_3 = getattr(prompt_module, "registryItem3", None)
            
            # 只有在至少有一個 registry item 存在時才執行 Reflection
            if registry_item_1:
                response, think_text = llm_model.ReflectionWorkflow(
                    query_engine, query, response, RegistryOutput, model_name,
                    registry_item_1=registry_item_1,
                    registry_item_2=registry_item_2,
                    registry_item_3=registry_item_3,
                    cancer_type=cancer_type
                )
                patients_predict = reader.post_process_fields(
                    id=patient_id,
                    generated=response,
                    patients_predict=patients_predict,
                    patients_label=patients_label,
                    response=response,
                    top_k=top_k,
                    think_text='NA',
                    field_map=field_map,
                    is_need_def=True
                )
            else:
                print(f"Warning: No registry items found for task {task_name}, skipping reflection")
        
        for col_name in fields:
            if patients_predict[patient_id][col_name] == 'NA':
                patients_predict[patient_id][col_name] = field_map[col_name][1]

    # 7. Final Evaluation, Output
    num_patients = len(patients_docs)
    avg_time = total_exec_time / num_patients
    avg_prompt_tokens = total_prompt_tokens / num_patients
    avg_completion_tokens = total_completion_tokens / num_patients

    print("\n--- Task Complete ---")
    print(f"Avg. Coding Time/Patient (sec): {avg_time:.4f}")
    print(f"Avg. Prompt Tokens/Patient: {avg_prompt_tokens:.4f}")
    print(f"Avg. Completion Tokens/Patient: {avg_completion_tokens:.4f}")

    return patients_predict, avg_time, avg_prompt_tokens, avg_completion_tokens
