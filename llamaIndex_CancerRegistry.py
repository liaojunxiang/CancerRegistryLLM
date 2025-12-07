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
    
    # 所有 16 種癌症類型
    all_cancers = [
        "bladder",
        "breast",
        "cervical",
        "colorectal",
        "esophageal",
        "gastric",
        "hematologic",
        "laryngeal",
        "liver",
        "lung",
        "nasopharyngeal",
        "oral",
        "ovarian",
        "prostate",
        "salivarygland",
        "uterus"
    ]
    
    # 資料集路徑
    raw_data_dir = rf'C:\Users\Liao Jun Xiang\Desktop\CancerRegistryLLM\raw_data'
    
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

    # --- MLflow Setup ---
    mlflow.set_tracking_uri(mlflow_uri)
    
    # 第一層資料夾名稱（頂級實驗組織）
    parent_experiment = "Cancer_Registry_Extraction_PNTN"
    
    # === 外層迴圈：遍歷所有 16 種癌症 ===
    for cancer in all_cancers:
        print(f"\n{'='*60}")
        print(f"開始處理：{cancer.upper()} 癌症")
        print(f"{'='*60}")
        
        # 構建該癌症類型的數據檔案路徑
        cancer_display = cancer.replace('_', ' ').title()
        data_file = os.path.join(raw_data_dir, f"PNTN_{cancer_display.replace(' ', '')}_Cancer.json")
        
        # 檢查檔案是否存在
        if not os.path.exists(data_file):
            print(f"警告：找不到檔案 {data_file}，跳過此癌症類型")
            continue
        
        # --- Load Data for this cancer type ---
        patient_data = []
        with open(data_file, 'r', encoding='utf-8') as f:
            for line in f:
                patient_data.append(json.loads(line))
        
        print(f"已載入 {len(patient_data)} 位患者的資料")
        # ==========================================
        # ★★★ 新增這一段：資料欄位名稱翻譯機 ★★★
        # 目的是讓資料配合程式碼 (HISTOLOGY -> HIST)，確保能算出分數
        # ==========================================
        for p in patient_data:
            # 1. 組織型態 (Histology)
            if 'HISTOLOGY' in p: p['HIST'] = p['HISTOLOGY']
            
            # 2. 淋巴結 (Nodes)
            if 'NODE_EXAMINED' in p: p['NEXAM'] = p['NODE_EXAMINED']
            if 'NODE_POSITIVE' in p: p['NPOSIT'] = p['NODE_POSITIVE']
            
            # 3. TNM 分期
            if 'PATH_T' in p: p['PT'] = p['PATH_T']
            if 'PATH_N' in p: p['PN'] = p['PATH_N']
            if 'PATH_M' in p: p['PM'] = p['PATH_M']
            
            # 4. 側性 (Laterality)
            if 'LATERALITY' in p: p['LATERAL'] = p['LATERALITY']
       
        # 設定 MLflow 實驗名稱
        # 所有癌症類型都記錄在同一個實驗中
        experiment_name = parent_experiment
        mlflow.set_experiment(experiment_name)
        
        with mlflow.start_run():
            
            # 1. Log Parameters to MLflow
            mlflow.log_params({
                "tasks": str(tasks),
                "cancer_type": cancer,
                "model_name": model,
                "reranker_model": reranker_model_name,
                "use_cot": cot,
                "use_reranker": use_rerank,
                "top_k": k,
                "data_file": data_file,
                "patient_count": len(patient_data)
            })
            
            # === 內層迴圈：遍歷所有任務 ===
            for task in tasks:
                print(f"\n  執行任務：{task}")
                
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
                output_path = os.path.join(output_dir, f"{cancer}_{task}_prediction.json")
                with open(output_path, 'w', encoding='utf-8') as f:
                    json.dump(patients_predict, f, indent=4)
                
                # Log output file as artifact
                mlflow.log_artifact(output_path, artifact_path=f"outputs/{cancer}/{task}")
                
                # === 添加算分功能 ===
                # 調用 JsonTextReader 的評估函數
                try:
                    from utils.JsonTextReader import JsonTextReader
                    reader = JsonTextReader(cancer)
                    
                    # 獲取該任務對應的欄位名稱
                    field_map_keys = list(patients_predict[list(patients_predict.keys())[0]].keys())
                    
                    # 針對該任務的主要欄位進行評估
                    # 修正：這裡的 Key 必須對應到 patients_predict (JSONL) 裡面的 Key
                    # 也就是我們在前面做過 mapping 的簡寫 (HIST, NEXAM, PT...)
                    task_field_map = {
                        'casiteLaterality': ['CASITE', 'LATERALITY'], # 這裡通常不用改，除非您有縮寫
                        'histology': ['HIST'],                        # HISTOLOGY -> HIST
                        'gradeP': ['GRADE_P'],                        # 確認一下 JSONL 裡是 GRADE 還是 GRADE_P
                        'nodeExaminedNodePositive': ['NEXAM', 'NPOSIT'], # NODE_EXAMINED -> NEXAM
                        'pathTNM': ['PT', 'PN', 'PM']                 # PATH_T -> PT
                    }
                    
                    if task in task_field_map:
                        for col_name in task_field_map[task]:
                            metrics, jsonl_path, eval_path = reader.write_and_evaluate_nodes(
                                model_name=model,
                                keywords_filter=False,
                                reranker=use_rerank,
                                reflection=True,
                                top_k=k,
                                patients_predict=patients_predict,
                                patients_label=patient_data,
                                path_str=raw_data_dir,
                                system_prompt_cot_exists=cot,
                                colName=col_name,
                                beta=1.0
                            )
                            
                            # Log evaluation metrics to MLflow
                            mlflow.log_metrics({
                                f"{task}_{col_name}_precision": metrics['precision'],
                                f"{task}_{col_name}_recall": metrics['recall'],
                                f"{task}_{col_name}_fscore": metrics['fscore']
                            })
                            
                            # Log evaluation file as artifact
                            mlflow.log_artifact(eval_path, artifact_path=f"evaluations/{cancer}/{task}")
                except Exception as e:
                    print(f"    ⚠ 評估失敗: {str(e)}")
                
                print(f"    ✓ {task} 完成 - 平均時間: {avg_time:.4f}秒")

    print("\n" + "="*60)
    print("--- 所有癌症類型的處理完成 ---")
    print(f"Results sent to MLflow server at {mlflow_uri}")
    print("="*60)