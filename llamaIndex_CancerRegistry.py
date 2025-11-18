

import os
import json
import mlflow
from dotenv import load_dotenv
from core_logic import run_extraction_task
from api.model_cache import get_models

if __name__ == "__main__":
    # --- Load environment variables ---
    load_dotenv()

    # --- 設定您要執行的任務和參數 ---
    # MLflow 伺服器網址
    mlflow_uri = "http://140.127.114.21:30010/" # <--- 在這裡修改您的 MLflow 伺服器網址

    # 任務名稱，可選: 'histology', 'gradeP', 'casiteLaterality', 'nodeExaminedNodePositive', 'pathTNM'
    tasks = ['histology', 'gradeP', 'casiteLaterality', 'nodeExaminedNodePositive', 'pathTNM']
    
    # 癌症類型
    cancer = "lung"
    
    # 資料集路徑
    data_path = rf'E:\Yuan\Project\htan_1\Corpus\2025_16_PNTN_移除非本院\raw_data\PNTN_Lung_Cancer.json'
    
    # LMStudio 中的模型名稱
    model = "deepseek-r1-distill-llama-8b"
    
    # Reranker 模型
    reranker_model_name = "BAAI/bge-reranker-v2-m3"
    
    # 是否使用 Chain-of-Thought (思維鏈)
    cot = True
    
    # 是否使用 Reranker
    use_rerank = True
    
    # 檢索的文檔數量
    k = 5
    # --- 設定結束 ---
    
    # --- Load Data ---
    patient_data = []
    with open(data_path, 'r', encoding='utf-8') as f:
        for line in f:
            patient_data.append(json.loads(line))

    # --- MLflow Setup ---
    mlflow.set_tracking_uri(mlflow_uri)
    mlflow.set_experiment(f"{cancer.title()}_Extraction_PNTN")
    
    with mlflow.start_run():
        
        # 1. Log Parameters to MLflow
        mlflow.log_params({
            "tasks": tasks,
            "cancer_type": cancer,
            "model_name": model,
            "reranker_model": reranker_model_name,
            "use_cot": cot,
            "use_reranker": use_rerank,
            "top_k": k,
            "data_path": data_path
        })
        
        for task in tasks:
            # Get models from cache or initialize them
            llm_model, reranker = get_models(
                task_name=task,
                cancer_type=cancer,
                model_name=model,
                reranker_model=reranker_model_name,
                use_cot=cot,
                use_reranker=use_rerank,
                top_k=k,
            )

            patients_predict, avg_time, avg_prompt_tokens, avg_completion_tokens = run_extraction_task(
                task_name=task,
                cancer_type=cancer,
                patient_data=patient_data,
                model_name=model,
                llm_model=llm_model,
                reranker=reranker,
                use_reranker=use_rerank,
                top_k=k
            )
            
            # Log overall metrics to MLflow
            mlflow.log_metrics({
                f"{task}_avg_coding_time_sec": avg_time,
                f"{task}_avg_prompt_tokens": avg_prompt_tokens,
                f"{task}_avg_completion_tokens": avg_completion_tokens
            })
            
            # Create a temporary directory for output files
            output_dir = "output"
            os.makedirs(output_dir, exist_ok=True)
            
            # Write prediction to file
            output_path = os.path.join(output_dir, f"{task}_prediction.json")
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(patients_predict, f, indent=4)
            
            # Log output file as artifact
            mlflow.log_artifact(output_path, artifact_path=f"outputs/{task}")

    print("\n--- MLflow logging complete. ---")
    print(f"Results sent to MLflow server at {mlflow_uri}")