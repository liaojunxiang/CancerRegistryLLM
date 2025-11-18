from llama_index.core import PromptTemplate
from llama_index.llms.huggingface import HuggingFaceLLM
import torch
from transformers import BitsAndBytesConfig
from llama_index.llms.lmstudio  import LMStudio
from llama_index.embeddings.huggingface import HuggingFaceEmbedding
from llama_index.core import Settings
from llama_index.core.callbacks import CallbackManager, TokenCountingHandler, LlamaDebugHandler
import re, os
from llama_index.core.callbacks.schema import EventPayload
from llama_index.core import VectorStoreIndex, Settings

# 1. Python 程式使用 os.getenv() 去 "讀取"
#    您在 docker run -e 中設定的那個環境變數。
ollama_host_url = os.getenv("OLLAMA_HOST")

# 檢查一下 (可選，但有助於除錯)
if not ollama_host_url:
    print("警告： OLLAMA_HOST 環境變數未設定！")
    ollama_host_url = "http://192.168.0.215:1234" # 本地開發用的預設值


class LLMModel():
    def __init__(self, modelName: str,rarankerModel: str, systemPrompt: str):
        self.modelName = modelName
        self.rarankerModel = rarankerModel
        self.systemPrompt = systemPrompt
        
        # Quantization
        self.quantizationConfig = BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_compute_dtype=torch.float16,
            bnb_4bit_quant_type="nf4",
            bnb_4bit_use_double_quant=True,
        )
        
        self.docIdxLlm = LMStudio(
            model_name=modelName,
            base_url=f"{ollama_host_url}/v1",
            api_key="lm-studio",
            max_tokens=000,
            system_prompt=systemPrompt,
            request_timeout=3000
        )

        self.embedModel = HuggingFaceEmbedding(model_name='BAAI/bge-m3')
        Settings.llm = self.docIdxLlm
        Settings.embed_model = self.embedModel
        self.token_counter = TokenCountingHandler()
        self.dbg = LlamaDebugHandler(print_trace_on_end=False)
        self.cbm = CallbackManager([self.token_counter, self.dbg])
        Settings.callback_manager = self.cbm
        
    def update_system_prompt(self, new_system_prompt: str):
        """直接更新 system prompt"""
        self.systemPrompt = new_system_prompt
        if hasattr(self.docIdxLlm, 'system_prompt'):
            self.docIdxLlm.system_prompt = new_system_prompt
        
    def ReflectionWorkflow(self,query_engine, query, wrong_output,RegistryOutput,ModelName, max_retries=3, registry_item_1='', registry_item_2='', registry_item_3='', cancer_type=''):
        previous_output = str(wrong_output)
        
        # 確保 registry_item_1 不是 None
        registry_item_string = registry_item_1 or ''
        
        if registry_item_2 and registry_item_2 != '':
            registry_item_string += f' and {registry_item_2}'
        if registry_item_3 and registry_item_3 != '':
            registry_item_string += f' and {registry_item_3}'
        
        for i in range(max_retries):
            reflection_prompt = """
            Your task is to accurately extract {registry_item_string} information for {cancer_type} from the provided input. The response must be unique, precise, and free of ambiguities, ensuring there are no multiple options or unclear elements.
            The output must be a single, valid JSON object with no additional text, explanations, or alternative options. If the required {registry_item_string} information is not available in the input, return a JSON object explicitly indicating their unavailability. Additionally, suggest consulting another report that may contain the necessary registry items.
            Previously, an incorrect response was generated as follows:
            {wrong_answer}
            Ensure the corrected response strictly adheres to the required format, avoiding any extraneous text, explanations, or repeated schema elements.
            """
            # print(f'retry {i+1}')
            reflection_prompt = reflection_prompt.format(
                wrong_answer=previous_output,
                registry_item_string = registry_item_string,
                cancer_type = cancer_type,
            )
            prompt = query
            prompt += reflection_prompt
            # print(f'before reflection: {reflection_prompt}\n')
            try:
                response = query_engine.query(prompt)
            except:    
                field_names = RegistryOutput.model_fields.keys()
                na_dict = {f: "NA" for f in field_names}
                response = RegistryOutput(**na_dict).model_dump()
            if 'deepseek-r1' in ModelName:
                if not isinstance(response, dict):
                    generated_json = response.response
                else:
                    generated_json = response
                raw_text = "\n".join(
                    e.payload[EventPayload.COMPLETION].text
                    for e in self.dbg.get_events()
                    if e.event_type.value == "llm"
                    and isinstance(e.payload, dict)
                    and EventPayload.COMPLETION in e.payload
                    )
                think_text = "\n\n".join(re.findall(r"(<think>.*?</think>)", raw_text, flags=re.DOTALL))
            else:
                if not isinstance(response, dict):
                    generated_json = response.response
                else:
                    generated_json = response
                think_text = 'NA'
            previous_output = generated_json
            # print(f'after reflection: {generated_json}\n')
            if all(v != "NA" for v in generated_json):
                break
        return generated_json, think_text
    
    def CreateDocIdxLLM(self, docs):
        index = VectorStoreIndex.from_documents(docs)
        return index

# # LLM model
# # selected_model = "llama-3.1-8b-instruct"
# # selected_model = "meta-llama/Llama-3.1-8B-Instruct"
# selected_model = "deepseek-r1-distill-llama-8b"
# # selected_model = "meta-llama/Llama-3.3-70B-Instruct"
# # selected_model = "deepseek-ai/DeepSeek-R1-Distill-Llama-70B"
# # selected_model = "deepseek-ai/DeepSeek-R1-Distill-Llama-8B"

# # Reranker model
# reranker_model = "BAAI/bge-reranker-v2-m3"

# # system_prompt = system_prompt
# system_prompt = system_prompt_cot

# # LLaMA-3.x
# query_wrapper_prompt = PromptTemplate(
#     "<|begin_of_text|><|start_header_id|>system<|end_header_id|>\n\n" + system_prompt + "<|eot_id|><|start_header_id|>user<|end_header_id|>\n\n{query_str}<|eot_id|><|start_header_id|>assistant<|end_header_id|>"
# )

# # DeepSeek-R1
# # query_wrapper_prompt = PromptTemplate(
# #     "<｜begin_of_sentence｜>" + system_prompt + "<｜User｜>{query_str}<｜Assistant｜>"
# # )

# # Quantization
# quantization_config = BitsAndBytesConfig(
#     load_in_4bit=True,
#     bnb_4bit_compute_dtype=torch.float16,
#     bnb_4bit_quant_type="nf4",
#     bnb_4bit_use_double_quant=True,
# )

# # LLaMA-3.x and DeepSeek-R1
# # doc_idx_llm = HuggingFaceLLM(
# #     context_window=120000,
# #     max_new_tokens=8000,
# #     generate_kwargs={"do_sample":False},
# #     tokenizer_name=selected_model,
# #     model_name=selected_model,
# #     device_map="auto", 
# #     system_prompt = system_prompt,   
# #     query_wrapper_prompt=query_wrapper_prompt,
# #     model_kwargs={"quantization_config": quantization_config}
# # )

# doc_idx_llm = LMStudio(
#     model_name=selected_model,
#     base_url="http://192.168.0.215:1234/v1",
#     api_key="lm-studio",
#     max_tokens=000,
#     system_prompt=system_prompt,
#     request_timeout=3000
# )