
import codecs, jsonlines
from typing import Optional, Dict, List
from pathlib import Path
from llama_index.core.readers.base import BaseReader
from llama_index.core import Document
import warnings
from pydantic import BaseModel, Field, create_model
from utils.LLMRegex import LLMRegex
import re
import json
import os

warnings.filterwarnings('ignore', category=UserWarning, message='TypedStorage is deprecated')

class JsonTextReader(BaseReader):
    def __init__(
        self,cancerType: str
    ) -> None:
        super().__init__()
        self.cancerType = cancerType
        self.LLMRegex = LLMRegex()
                
    def loadData(
        self, patient_data: list, extra_info: Optional[Dict] = None
    ) -> List[Document]:
        
        patients = {}
        
        for f in patient_data:
            fid = f["ID"].strip()
            docs = []
            for i in f["Reports"]:
                date = i['Reports_Date'].strip()
                type = i['Reports_Type'].strip()
                
                text = '\n'.join(str(element) for element in i["Sentences"])
                metadata = {
                    "report_type": type,
                    "report_date": date
                }
                doc = Document(
                    text = text,
                    metadata = metadata
                )
                docs.append(doc)
            patients[fid] = docs
        return patients
    
    def loadReportCol(self,patient_data: list,fields):
        patientsLabel = dict()
        flag = False
        for obj in patient_data:
            if obj['ID'].strip() not in patientsLabel.keys():
                patientsLabel[obj['ID'].strip()] = dict()
                flag = False
            else:
                flag = True
            for f in fields:
                if flag:
                    patientsLabel[obj['ID'].strip()][f].append(obj[f])
                else:
                    patientsLabel[obj['ID'].strip()][f] = [obj[f]]
        return patientsLabel
    
    def setValidCodesAndCode_andKeywords(self, valid_codes: list[str], code_and_keywords: dict[str, str]):
        self.LLMRegex.setValidCodesAndCode_andKeywords(valid_codes, code_and_keywords)
    
    def make_registry_output_model(self,**registry_items):
        fields = {
            "explain": (str, Field(..., description="Provide a clear explanation based on the document")),
            "cite": (str, Field(..., description="Cite relevant passages")),
        }
        for var_name, desc in registry_items.items():
            field_name = desc
            fields[field_name] = (
                str,
                Field(..., description=f"Extracted code for {desc}")
            )
        return create_model(f"{self.cancerType.title().replace(' ', '')}RegistryOutput", **fields)
    

    def _set_na_defaults(self,id, patients_predict, patients_label_item, field_map, 
                        include_think=False, explain_default='NA', 
                        cite_default='NA', think_default='NA'):
        """
        輔助函數：在發生嚴重錯誤時，將所有欄位設置為其各自的【默認值】。
        """
        # 設置在 field_map 中定義的欄位及其默認值
        for predict_key, (json_key, default_val) in field_map.items():
            patients_predict[id][predict_key] = default_val
            # 設置 _ACTUAL 欄位
            patients_predict[id][f"{predict_key}_ACTUAL"] = ','.join(patients_label_item.get(predict_key, []))
        
        # 設置固定的 'EXPLAIN' 和 'CITE' 欄位的默認值
        patients_predict[id]['EXPLAIN'] = explain_default
        patients_predict[id]['CITE'] = cite_default
        
        if include_think:
            patients_predict[id]['THINK'] = think_default

    def post_process_fields(self,id, generated, patients_predict, patients_label, 
                            response, top_k, think_text, field_map,is_need_def = False,
                            explain_default='NA', cite_default='NA', think_default='NA'):
        """
        重構後的後處理函數，允許為每個欄位指定默認值。

        Args:
            id (str): 患者 ID。
            generated_text (str): 模型生成的原始文本。
            patients_predict (dict): 用於存儲預測結果的字典。
            patients_label (dict): 包含真實標籤的字典。
            response (object): 包含 source_nodes 的響應物件。
            top_k (int): 要處理的 source_nodes 數量。
            think_text (str): 模型的 'think' 文本，或 'NA'。
            field_map (dict): 
                一個映射字典 {predict_key: (json_key, default_value)}
                範例: {
                        'CASITE': ('primary site', 'C00.0'), 
                        'LATERALITY': ('laterality', '0')
                    }
            explain_default (str, optional): 'explain' 欄位的默認值. Defaults to 'NA'.
            cite_default (str, optional): 'cite' 欄位的默認值. Defaults to 'NA'.
            think_default (str, optional): 'think' 欄位的默認值. Defaults to 'NA'.
        """
        
        patients_label_item = patients_label.get(id, {})
        include_think = (think_text != 'NA')
        
        try:

            # --- 1. 處理所有在 field_map 中定義的參數化欄位 ---
            for predict_key, (json_key, default_val) in field_map.items():
                try:
                    # 從 JSON 中提取值
                    value = getattr(generated, json_key).strip()
                    
                    if json_key == 'histology':
                        value = self.LLMRegex.HistologyRegex(value)
                    elif json_key == 'pathologic T':
                        value = self.LLMRegex.pathTRegex(value)
                    elif json_key == 'pathologic N':
                        value = self.LLMRegex.pathNRegex(value)
                    elif json_key == 'pathologic M':
                        value = self.LLMRegex.pathMRegex(value)
                        
                    
                    patients_predict[id][predict_key] = value
                    
                except Exception:
                    if is_need_def:
                        # 如果 JSON 中缺少該鍵，則使用您指定的 default_val
                        patients_predict[id][predict_key] = default_val
                    else:
                        # 否則設置為 'NA'
                        patients_predict[id][predict_key] = 'NA'
                
                # 設置 'ACTUAL' 欄位 (邏輯不變)
                patients_predict[id][f"{predict_key}_ACTUAL"] = ','.join(patients_label_item.get(predict_key, []))

            # --- 2. 處理固定的 'EXPLAIN' 和 'CITE' 欄位 ---
            try:
                patients_predict[id]['EXPLAIN'] = generated.explain.strip()
            except Exception:
                # 使用您指定的默認值
                patients_predict[id]['EXPLAIN'] = explain_default
                
            try:
                patients_predict[id]['CITE'] = generated.cite.strip()
            except Exception:
                # 使用您指定的默認值
                patients_predict[id]['CITE'] = cite_default

            # --- 3. 處理 'THINK' 欄位 ---
            if include_think:
                patients_predict[id]['THINK'] = think_text
            # (如果 'THINK' 欄位也需要在 JSON 中解析，可以仿照 EXPLAIN 和 CITE 進行修改)

        except Exception as e:
            # 如果 JSON 查找或解析失敗 (嚴重錯誤)，使用 _set_na_defaults 設置所有默認值
            self._set_na_defaults(id, patients_predict, patients_label_item, 
                            field_map, include_think, 
                            explain_default, cite_default, think_default)

        # --- 4. 處理 Source Nodes (此部分邏輯不變) ---
        for i in range(top_k):
            node = 'SOURCE_NODES_' + str(i+1)
            patients_predict[id][node] = {} 
            try:
                patients_predict[id][node]['metadata'] = response.source_nodes[i].metadata
                patients_predict[id][node]['score'] = response.source_nodes[i].score
                patients_predict[id][node]['text'] = response.source_nodes[i].text
            except Exception:
                patients_predict[id][node]['metadata'] = 'NA'
                patients_predict[id][node]['score'] = 'NA'
                patients_predict[id][node]['text'] = 'NA'
        
        
        
        # --- 5. 最終的 .split() 清理 (已參數化) ---
        for predict_key in field_map.keys():
            if predict_key in patients_predict[id]:
                current_value = patients_predict[id][predict_key]
                # 確保值不是 'NA' 或您設定的其他默認值 (如果該默認值包含冒號)
                # 這裡我們假設默認值(如 'C00.0') 本身是不需要 split 的
                # 我們只 split 那些模型可能返回 "C50.9: Breast" 這種格式的
                if ':' in str(current_value):
                    patients_predict[id][predict_key] = current_value.split(':')[0].strip()
        
        return patients_predict
    
    
    
    def _build_filename_stem(self,hospital_name: str, model_name: str, 
                         k_val: int, t_val: int, keywords_filter: bool, 
                         reranker: bool, reflection: bool, reasoning_mode: str,colName:str,cancerType:str) -> str:
        """
        輔助函數：根據所有參數動態生成【不含後綴】的檔名基礎 (stem)。
        """
        # 基礎名稱
        stem = f"{hospital_name}_{cancerType}Cancer_{colName}_{model_name.replace('/', '-')}"
        
        # K 值
        stem += f"_k{k_val}"
        
        # Reranker
        if reranker:
            stem += f"_rerank_t{t_val}"
            
        # Filter
        stem += "_filter"
        if keywords_filter:
            stem += "_keywords"
            
        # Reflection
        if reflection:
            stem += "_reflection"
            
        # Reasoning
        stem += f"_{reasoning_mode}_compact"
        
        return stem

    def _calculate_metrics_for_field(self,field_name: str, patients_predict: Dict, 
                                    patients_label: Dict, beta: float) -> Dict[str, float]:
        """
        輔助函數：針對指定的欄位 (例如 "NODE_EXAMINED") 計算 TP/FP/FN 和 P/R/F。
        """
        tp, fp, fn = 0, 0, 0
        field_name_actual = f"{field_name}_ACTUAL"

        # 修改：直接遍歷 patients_predict 的 keys (即病人 ID)
        # 這樣就不會因為 patients_label 是 list 而報錯 'list object has no attribute items'
        for k in patients_predict.keys():
            # 從 RAG 拿到的預測結果 (更穩健的 .get() 寫法)
            patient_pred = patients_predict.get(k, {})
            predict_str = patient_pred.get(field_name, '')
            if isinstance(predict_str, list):
                predict_str = predict_str[0] if predict_str else ''
            actual_str = patient_pred.get(field_name_actual, '')
            
            # 預測值列表
            predict_list = [str(predict_str).strip().upper()]
            # 實際值列表 (包含 '0' 填充)
            # 修正：不要用 re.split(r'[,/]', ...) 因為這會把 8130/3 拆成 8130 和 3
            # 我們應該只用逗號分隔多個值
            actual_list = [x.strip().upper() for x in str(actual_str).split(',') if x.strip()]
            
            # 評估 TP/FP/FN
            # 修正：使用精確匹配 (==) 而不是包含 (in)，避免 '1' 匹配到 '10' 這種情況
            # 同時增加 debug print 以便排查問題
            is_match = False
            for act in actual_list:
                for pred in predict_list:
                    # 嘗試直接比對
                    if act == pred:
                        is_match = True
                        break
                    # 嘗試移除小數點後比對 (例如 8140/3 vs 81403)
                    if act.replace('/', '') == pred.replace('/', ''):
                        is_match = True
                        break
                    # 嘗試移除 'M' 前綴 (例如 M8140/3 vs 8140/3)
                    if act.replace('M', '') == pred.replace('M', ''):
                        is_match = True
                        break
                if is_match:
                    break
            
            if is_match:
                tp += 1
            elif any(p in ['NA', 'N/A', ''] for p in predict_list) or not predict_list:
                fn += 1
            else:
                # 如果預測了值但與實際值不符，視為 FP (誤報) 和 FN (漏報)
                fp += 1
                fn += 1

        # 計算 P, R, F-score
        if (tp + fp) == 0:
            precision = 0.0
        else:
            precision = tp / (tp + fp)
            
        if (tp + fn) == 0:
            recall = 0.0
        else:
            recall = tp / (tp + fn)
            
        if (precision + recall) == 0:
            fscore = 0.0
        else:
            fscore = (1 + beta**2) * precision * recall / ((beta**2) * precision + recall)

        return {"precision": precision, "recall": recall, "fscore": fscore}

    def write_and_evaluate_nodes(self, model_name: str, keywords_filter: bool, 
                                reranker: bool, reflection: bool, top_k: int, 
                                patients_predict: Dict, patients_label: Dict, 
                                path_str: str, system_prompt_cot_exists: bool, 
                                colName = str,
                                beta: float = 1.0):
        """
        主函數：
        1. 生成檔名
        2. 寫入 .jsonl 預測檔
        3. 計算指標
        4. 寫入 _eval.txt 評估檔
        5. 將結果印出
        6. 返回指標和文件路徑以供 MLflow 記錄
        """
        
        # --- 0. 創建 output 資料夾 (如果不存在) ---
        output_dir = Path("output")
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # --- 1. 處理依賴並生成檔名 ---
        hospital_name = path_str.split(os.path.sep)[1]
        reasoning_mode = 'cot' if system_prompt_cot_exists else 'nocot'
        
        # 決定 K 值
        k_val = top_k * 2 if reranker else top_k
        t_val = top_k
        
        # 呼叫輔助函數，生成檔名基礎 (stem)
        base_stem = self._build_filename_stem(
            hospital_name, model_name, k_val, t_val, 
            keywords_filter, reranker, reflection, reasoning_mode,colName,self.cancerType
        )
        
        # 生成最終的 .jsonl 檔路徑 (在 output 資料夾內)
        jsonl_write_path = output_dir / f"{base_stem}.jsonl"
        
        # 生成最終的 _eval.txt 檔路徑 (動態插入 beta，在 output 資料夾內)
        eval_stem = base_stem.replace(f"_k{k_val}", f"_b{beta}_k{k_val}", 1)
        eval_write_path = output_dir / f"{eval_stem}_eval.txt"

        # --- 2. 寫入 .jsonl 預測檔 ---
        with jsonlines.open(jsonl_write_path, mode='w') as w:
            for k, v in patients_predict.items():
                w.write(dict([(k, v)]))

        # --- 3. 計算指標 (呼叫兩次輔助函數) ---
        metrics = self._calculate_metrics_for_field(
            colName, patients_predict, patients_label, beta
        )

        # --- 4. 寫入 _eval.txt 評估檔 ---
        with open(eval_write_path, 'w', encoding='utf-8') as w:
            w.write(f'{colName}\n')
            w.write(f'\tPrecision: {round(metrics["precision"], 4)}\n')
            w.write(f'\tRecall: {round(metrics["recall"], 4)}\n')
            w.write(f'\tF-score: {round(metrics["fscore"], 4)}\n')
            
        # --- 5. 將結果印出 ---
        print(f'--- Evaluation for {colName} ---')
        print(f'Precision: {round(metrics["precision"], 4)}')
        print(f'Recall: {round(metrics["recall"], 4)}')
        print(f'F-score: {round(metrics["fscore"], 4)}')
        print(f"Results saved to {jsonl_write_path} and {eval_write_path}")

        # --- 6. 返回指標和文件路徑 (轉換為字串) ---
        return metrics, str(jsonl_write_path), str(eval_write_path)
            