
import sys
import os
from fastapi import FastAPI, HTTPException, Body
from pydantic import BaseModel, Field
from typing import List, Dict, Any
from datetime import datetime

# Add the project root to the Python path to allow importing from 'core_logic' and 'api.model_cache'
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core_logic import run_extraction_task
from api.model_cache import get_models
from api.examples import extraction_request_example

app = FastAPI(
    title="Cancer Registry Extraction API",
    description="An API to extract cancer registry data from patient reports.",
    version="1.0.0",
)

# --- Fixed Model Settings ---
FIXED_MODEL_NAME = "deepseek-r1-distill-llama-8b"
FIXED_RERANKER_MODEL = "BAAI/bge-reranker-v2-m3"
FIXED_USE_COT = True
FIXED_USE_RERANKER = True
FIXED_TOP_K = 5

# --- Predefined Tasks ---
ALL_TASKS = ['histology', 'gradeP', 'casiteLaterality', 'nodeExaminedNodePositive', 'pathTNM']

TASK_FIELD_MAPPING = {
    'histology': ['HISTOLOGY'],
    'gradeP': ['GRADE_P'],
    'casiteLaterality': ['CASITE', 'LATERALITY'],
    'nodeExaminedNodePositive': ['NODE_EXAMINED', 'NODE_POSITIVE'],
    'pathTNM': ['PATH_T', 'PATH_N', 'PATH_M']
}


class ReportItem(BaseModel):
    ReportType: str = Field(..., description="Type of the report (e.g., Pathology, Clinical).")
    ReportContent: str = Field(..., description="The full text content of the report.")
    ReportDate: str = Field(..., description="The date of the report.")

class ExtractionRequest(BaseModel):
    patientId: str = Field(..., description="Unique identifier for the patient.")
    cancerType: str = Field(..., description="The type of cancer (e.g., 'lung', 'breast').")
    reports: List[ReportItem] = Field(..., description="A list of patient reports.")

    model_config = {
        "json_schema_extra": {
            "examples": [
                extraction_request_example
            ]
        }
    }

class TaskResult(BaseModel):
    coding: str = Field(..., description="The extracted coding for the registry item.")
    cite: str = Field(..., description="Relevant passages cited from the report.")
    explain: str = Field(..., description="Explanation based on the document.")

class ExtractionResponse(BaseModel):
    # Dynamically define fields for each task
    # Example: histology: TaskResult, gradeP: TaskResult, etc.
    # This will be handled by creating a dynamic Pydantic model or just returning Dict[str, TaskResult]
    # For simplicity, we'll use Dict[str, TaskResult] directly in the return.
    pass # Actual fields will be added dynamically in the endpoint

@app.post("/analysis", response_model=Dict[str, TaskResult],tags=["LLM"])
async def analysis_patient_data(request: ExtractionRequest = Body(...)):
    """
    Processes a single patient's reports to extract cancer registry information for all predefined tasks.
    """
    
    # Transform incoming request data into the format expected by run_extraction_task
    transformed_patient_data = []
    patient_reports_for_core_logic = []
    for report in request.reports:
        patient_reports_for_core_logic.append({
            "Reports_Date": report.ReportDate, # Placeholder date as it's not in the input
            "Reports_Type": report.ReportType,
            "Sentences": report.ReportContent.split('\n') # Split content into sentences
        })
    
    transformed_patient_data.append({
        "ID": request.patientId,
        "Reports": patient_reports_for_core_logic
    })

    all_tasks_results: Dict[str, TaskResult] = {}

    for task_name in ALL_TASKS:
        try:
            # Get models from cache or initialize them
            llm_model, reranker = get_models(
                task_name=task_name,
                cancer_type=request.cancerType,
                model_name=FIXED_MODEL_NAME,
                reranker_model=FIXED_RERANKER_MODEL,
                use_cot=FIXED_USE_COT,
                use_reranker=FIXED_USE_RERANKER,
                top_k=FIXED_TOP_K,
            )
            try:
                predictions, _, _, _ = run_extraction_task(
                    task_name=task_name,
                    cancer_type=request.cancerType,
                    patient_data=transformed_patient_data,
                    model_name=FIXED_MODEL_NAME,
                    llm_model=llm_model,
                    reranker=reranker,
                    use_reranker=FIXED_USE_RERANKER,
                    top_k=FIXED_TOP_K,
                    is_api_call=True
                )
                
                # Extract the relevant prediction for the current patient and task
                patient_prediction = predictions.get(request.patientId, {})
            except Exception as e:
                print(f"Error during extraction for task {task_name} and patient {request.patientId}: {e}")
                patient_prediction = {}
            # Get field names for this task
            fields = TASK_FIELD_MAPPING.get(task_name, [task_name.upper()])
            
            # Populate results for each field
            for field in fields:
                all_tasks_results[field] = {
                    "coding": patient_prediction.get(field, 'NA'),
                    "cite": patient_prediction.get('CITE', 'NA'),
                    "explain": patient_prediction.get('EXPLAIN', 'NA')
                }
        except ValueError as e:
            all_tasks_results[task_name] = {
                "coding": "ERROR",
                "cite": "NA",
                "explain": f"Error processing task: {str(e)}"
            }
            print(f"Error processing task {task_name} for patient {request.patientId}: {e}")
        except Exception as e:
            all_tasks_results[task_name] = {
                "coding": "UNEXPECTED_ERROR",
                "cite": "NA",
                "explain": f"An unexpected error occurred for task: {str(e)}"
            }
            print(f"Unexpected error processing task {task_name} for patient {request.patientId}: {e}")

    return all_tasks_results

@app.get("/", include_in_schema=False)
async def root():
    return {"message": "Welcome to the Cancer Registry Extraction API. Go to /docs for documentation."}
