#!/usr/bin/env python
# coding: utf-8

# In[ ]:


import re
import codecs, jsonlines

from typing import Optional, Dict, List

from pathlib import Path    

from llama_index.core.readers.base import BaseReader

from llama_index.core import Document 

import warnings
warnings.filterwarnings('ignore', category=UserWarning, message='TypedStorage is deprecated')


# # Cancer Code List

# In[ ]:


lung_cancer_list = ['C339', 'C340', 'C341', 'C342', 'C343', 'C348', 'C349']
#定義肺癌的 ICD-10 原發部位代碼清單，後面會用它來「只篩選肺癌個案」


# # Dataset Loader

# In[ ]:


class JsonTextReader(BaseReader):
    def __init__(
        self
    ) -> None:
        super().__init__()
                
    def load_data(
        self, file: Path, extra_info: Optional[Dict] = None
    ) -> List[Document]:
        
        
        patients = {}
        files = codecs.open(file, 'r', encoding = 'utf-8')
        fs = jsonlines.Reader(files) 
        for f in fs:
            fid = f["ID"]
            if f["CASITE"].upper() not in lung_cancer_list:
                continue
            docs = []
            for i in f["Reports"]:
                date = i['Reports_Date']
                type = i['Reports_Type']
                
                if ((type != 'Check Report') and (type not in report_type)):
                    continue # filter irrelevant report_type
                text = '\n'.join(str(element) for element in i["Sentences"])
                metadata = {
                    "file_path": str(file),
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
    #自訂一個讀檔器，把 JSONL 格式的資料載入後，針對每位病人把不同日期/不同類型的報告轉成 LlamaIndex 的 Document 物件
    # ，並加上 metadata（報告日期、類型、檔名）


# In[ ]:

if __name__ == "__main__":

    reader = JsonTextReader()
    #讀檔器


    # In[ ]:


    '''
    CSBJ KMUH
    Lung Cancer
    '''
    path = f'datasets/KMUH/CRC_testset/KMUH_CSBJ_LungCancer_AddTSIZE_v2.jsonl'

    report_type_path = f'datasets/KMUH/KMUH_LungCancer_report_type_tagged.txt' # filter irrelevant report_type
    #設定資料路徑 & 讀入標籤與允許的報告類型清單


    # In[ ]:


    '''
    CSBJ KMUH
    Lung Cancer
    '''

    fields = ['CASITE', 'LATERALITY', 'HISTOLOGY', 'BEHAVIOR', 'GRADE_C', 'GRADE_P', 'DIAG_CONFIRM', 'MCONF_DT', 'PI', 'LVI', 'NODE_EXAMINED', 'NODE_POSITIVE', 'SDIAG_DT', 'SDIAG', 'PATH_T', 'PATH_N', 'PATH_M', 'PDESCR', 'CDESCR', 'DIAG_DT', 'AJCC', 'OSTAGE', 'OSTAGE_CLIN', 'FC_DT', 'FIRST_OP_DATE', 'OPMARGS', 'SMARGING_D', 'OPLNSCOPE', 'FU_DT', 'HEIGHT', 'WEIGHT', 'SMOKING', 'BTCHEW', 'DRINKING', 'ECOG', 'SSF2', 'SSF5', 'SSF6', 'SSF7', 'TSIZE']
    patients_label = dict()
    flag = False
    with jsonlines.open(path, 'r') as jsonl_f:
        for obj in jsonl_f:
            if obj['CASITE'].upper() not in lung_cancer_list:
                continue
            if obj['ID'] not in patients_label.keys():
                patients_label[obj['ID']] = dict()
                flag = False
            else:
                flag = True
            for f in fields:
                if flag:
                    patients_label[obj['ID']][f].append(obj[f])
                else:
                    patients_label[obj['ID']][f] = [obj[f]]
    report_type = list() # filter irrelevant report_type
    with open(report_type_path, 'r', encoding='utf8') as r:
        lines = r.readlines()
        for line in lines:
            report_type.append(line.strip())
    patients = reader.load_data(path)
    #輸入位置
    # 設定資料檔路徑 path（你的 JSONL 放哪裡）
    #設定報告類型白名單 report_type_path（txt 每行一種報告名字）
    #讀 JSONL，組出每位病人的真值標籤 patients_label（例如 CASITE, LATERALITY, HISTOLOGY, PT/PN/PM, TSIZE… 
    #        都會整理成 list，因為一位病人可能不同時間有多值）
    #讀白名單文字檔，產生 report_type 陣列


    # # Diagnosis Template - Linked (PS/L and EN/PN)
    # #診斷模板 - 連結（PS/L 和 EN/PN）

    # ## Primary Site and Laterality原發部位和側向性

    # In[ ]:


    # PS/L
    cancer_type = 'lung cancer'
    registry_item_1 = 'primary site'
    registry_item_2 = 'laterality'
    anatomical_system = 'respiratory system (e.g., trachea, main bronchus, lung lobes)'
    #把 PS/L（原發部位/側別） 這個任務的「領域語境」先定好，後面會把它們嵌入到檢索的查詢與 system prompt。


    # In[ ]:


    query = f'Retrieve the earliest clinical or pathological reports that document the diagnosis and characterization of primary {cancer_type}, with a specific focus on the {registry_item_1} and {registry_item_2} within the {anatomical_system}. Prioritize documents that explicitly address the {registry_item_1}, {registry_item_2}, and the specific tissues or organs involved. The {registry_item_1} refers to the exact region within the {anatomical_system} where the cancer originates, while {registry_item_2} indicates whether the cancer is localized to one side or involves both sides of the paired organ.'
    #定義「檢索器」要找的內容描述


    # In[ ]:


    system_prompt = f'''Your task is to accurately identify and confirm the {registry_item_1} and {registry_item_2} for diagnosing {cancer_type} based on the information provided in a clinical or pathological report. These items may pertain to specific regions or characteristics relevant to the {anatomical_system}. Your analysis must rely solely on the document's content, considering factors such as the document's date and the organs or tissues examined.

    Primary Site
    Determine the exact region within the respiratory system where the lung cancer is located by referencing the following codes:
    C339: Trachea
    C340: Main bronchus
    C341: Upper lobe of the lung
    C342: Middle lobe of the lung
    C343: Lower lobe of the lung
    C348: Overlapping lesion of the lung
    C349: Lung, not otherwise specified (NOS)

    For cases not classified as multiple primary tumors, if a single anatomical location includes both invasive and in situ lesions at different sub-sites, the primary site should be coded based on the invasive component.

    Laterality
    Identify the laterality using these codes:
    1: Right side
    2: Left side
    3: Unilateral, origin unclear
    4: Bilateral, origin unclear

    If the tumor is located on the right side, ensure the laterality is coded as 1. If located on the left side, code it as 2.
    If the laterality is unspecified but the tumor is confined to one side of a paired organ, code as 3.
    For lung cancer cases with bilateral tumor involvement and no definitive identification of the primary laterality, code as 4.

    Your response must be a single, valid JSON object with the following structure:
    "explain": "[Provide a clear explanation based on the document]",
    "cite": "[Cite relevant passages]",
    "{registry_item_1}": "[Extracted code for {registry_item_1}]"
    "{registry_item_2}": "[Extracted code for {registry_item_2}]"

    The answer must be unique, with no multiple options or ambiguous results.
    If the correct {registry_item_1} and {registry_item_2} cannot be determined due to insufficient or irrelevant information, respond with "NA".
    Do not include any additional outputs or explanations outside the JSON object.
    Your response must strictly follow the specified JSON format to ensure clarity and compliance with the task requirements.'''
    #這是 PS/L 的主 Prompt，內容通常會包含：
    #你是做肺癌登記抽取的助手
    #要抽出 CASITE（像 C349）、LATERALITY（側別碼），並要求回傳 JSON 片段
    #規範找證據、處理矛盾、缺值時回傳 NA、需要附上 EXPLAIN（理由）與 CITE（哪一句話）等


    # ## Node Examined and Node Positive節點已檢查且節點陽性

    # In[ ]:


    # NE/NP
    cancer_type = 'lung cancer'
    registry_item_1 = 'regional lymph nodes examined'
    registry_item_2 = 'regional lymph nodes positive'
    anatomical_system = 'respiratory system (e.g., trachea, main bronchus, lung lobes)'


    # In[ ]:


    query = f'Retrieve the earliest clinical or pathological reports that document the diagnosis and characterization of primary {cancer_type}, with a specific focus on the {registry_item_1} and {registry_item_2} within the {anatomical_system}. Prioritize documents that explicitly address the {registry_item_1}, {registry_item_2}, and the specific tissues or organs involved. This query is strictly limited to regional lymph nodes and explicitly excludes distant lymph nodes. The objective is to extract data from the initial course of treatment, specifically the total number of regional lymph nodes examined pathologically and the total number of regional lymph nodes that tested positive.'


    # In[ ]:


    system_prompt = f'''Your task is to accurately identify and confirm the {registry_item_1} and {registry_item_2} for diagnosing {cancer_type} based on the information provided in a clinical or pathological report. These items may pertain to specific regions or characteristics relevant to the {anatomical_system}. Your analysis must rely solely on the document's content, considering factors such as the document's date and the organs or tissues examined.

    Regional Lymph Nodes Examined
    Extract the total number of regional lymph nodes examined during the initial treatment using the following coding scheme:
    00: Clinical evaluation only. No pathological examination of lymph nodes. Dissection of lymph node drainage areas was performed, but no lymphoid tissue was identified during pathological examination.
    01–89 (substitute with actual values): Number of lymph nodes examined ranges from 1 to 89. Record the exact number as specified in the report (e.g., "10" if 10 nodes were examined).
    95: No lymph nodes removed (e.g., via aspiration or core biopsy).
    96: Lymph nodes removed, but the exact number is unknown (via sampling).
    97: Lymph nodes removed, but the exact number is unknown (via dissection).

    If coded as 00, the "regional lymph nodes positive" field must be 98.
    Include all lymph nodes removed via diagnostic procedures (e.g., aspiration, core biopsy) and surgical excision (e.g., dissection) in the total count.
    For lymph nodes from the same chain:
    Count only the surgical excision samples in the total.
    Do not sum counts from diagnostic procedures and surgical excision performed on the same chain.
    For lymph nodes from different chains:
    Sum counts from diagnostic procedures and surgical excision.
    If the source of a diagnostic sample is unclear, assume it originates from the same chain as the surgical excision and do not sum the counts.
    In cases of discrepancies, prioritize the following sources in order: final diagnosis, CAP protocol, microscopic report, and gross description.

    Regional Lymph Nodes Positive
    Extract the total number of positive regional lymph nodes during the initial treatment using the following coding scheme:
    00: No regional lymph node involvement.
    01–89 (substitute with actual values): Number of positive lymph nodes ranges from 1 to 89. Record the exact number as specified in the report (e.g., "2" if 2 nodes are positive).
    95: Positive lymph nodes identified (via aspiration or core biopsy).
    97: Positive lymph nodes identified, but the exact number is unknown.
    98: Clinical evaluation only. No lymph nodes removed or examined. Dissection of lymph node drainage areas was performed, but no lymphoid tissue was identified in pathological examination.

    If coded as 98, the "regional lymph nodes examined" field must be 00.
    For lymph nodes from the same chain:
    Count only the surgical excision samples in the total.
    Do not sum counts from diagnostic procedures and surgical excision performed on the same chain.
    For lymph nodes from different chains:
    Sum counts from diagnostic procedures and surgical excision.
    If the source of a diagnostic sample is unclear, assume it originates from the same chain as the surgical excision and do not sum the counts.
    In cases of discrepancies, prioritize the following sources in order: final diagnosis, CAP protocol, microscopic report, and gross description.

    Your response must be a single, valid JSON object with the following structure:
    "explain": "[Provide a clear explanation based on the document]",
    "cite": "[Cite relevant passages]",
    "{registry_item_1}": "[Extracted code for {registry_item_1}]"
    "{registry_item_2}": "[Extracted code for {registry_item_2}]"

    The answer must be unique, with no multiple options or ambiguous results.
    If the correct {registry_item_1} and {registry_item_2} cannot be determined due to insufficient or irrelevant information, respond with "NA".
    Do not include any additional outputs or explanations outside the JSON object.
    Your response must strictly follow the specified JSON format to ensure clarity and compliance with the task requirements.'''
    #定義 EN/PN 的語境字串、檢索 query、以及 LLM 的 system_prompt，抽取目標換成「檢查淋巴結數（NODE_EXAMINED）」與「陽性淋巴結數（NODE_POSITIVE）」。


    # ## Pathologic TNM

    # In[ ]:


    # T/N/M
    cancer_type = 'lung cancer'
    registry_item_1 = 'pathologic T'
    registry_item_2 = 'pathologic N'
    registry_item_3 = 'pathologic M'
    anatomical_system = 'respiratory system (e.g., trachea, main bronchus, lung lobes)'


    # In[ ]:


    query = f'Retrieve the earliest clinical or pathological reports that document the diagnosis and characterization of primary {cancer_type}, with a specific focus on the {registry_item_1}, {registry_item_2} and {registry_item_3} within the {anatomical_system}. Prioritize documents that explicitly address the {registry_item_1}, {registry_item_2}, {registry_item_3} and the specific tissues or organs involved. Specifically, {registry_item_1} refers to the size or extent of invasion of the primary tumor in the {anatomical_system}; {registry_item_2} pertains to the presence and extent of regional lymph node metastases; and {registry_item_3} indicates whether distant metastases are present.'


    # In[ ]:


    system_prompt = f'''Your task is to accurately identify and confirm the {registry_item_1}, {registry_item_2} and {registry_item_3} for diagnosing {cancer_type} based on the information provided in a clinical or pathological report. These items may pertain to specific regions or characteristics relevant to the {anatomical_system}. Your analysis must rely solely on the document's content, considering factors such as the document's date and the organs or tissues examined.

    Pathologic T
    Extract the pathologic T code, indicating primary tumor size or extent of invasion, using the following coding scheme:
    X: TX
    1A: T1a
    1B: T1b
    1C: T1c
    1M: T1mi/T1mic
    2A: T2a
    2B: T2b
    3: T3
    4: T4
    IS: Tis

    Pathologic T codes typically appear in the format T(pathologic T code)N(pathologic N code)[M(pathologic M code)], where the pathologic M code is optional. Extract and encode the pathologic T information using this format.
    If lung carcinoma cells are identified through sputum cytology but no tumor is detected in other examinations, code it as X (occult carcinoma).

    Pathologic N
    Extract the pathologic N code, reflecting regional lymph node involvement, using the following coding scheme:
    X: NX
    0: N0
    1: N1
    2: N2
    3: N3

    Pathologic N codes also follow the format T(pathologic T code)N(pathologic N code)[M(pathologic M code)], where the pathologic M code is optional. Extract and encode the pathologic N information accordingly.

    Pathologic M
    Extract the pathologic M code, representing distant metastasis, using the following coding scheme:
    1A: M1a
    1B: M1b
    1C: M1c
    B: pM (cannot be coded as X or 0, and should be coded as B)
    CC: M1c (metastases discovered intraoperatively or postoperatively without histological confirmation)

    Pathologic M codes may or may not appear in the format T(pathologic T code)N(pathologic N code)[M(pathologic M code)]. If the format excludes the pathologic M code, default it to B.
    Unless microscopic evidence confirms cancer metastasis, pathologic M is coded as B.

    Your response must be a single, valid JSON object with the following structure:
    "explain": "[Provide a clear explanation based on the document]",
    "cite": "[Cite relevant passages]",
    "{registry_item_1}": "[Extracted code for {registry_item_1}]"
    "{registry_item_2}": "[Extracted code for {registry_item_2}]"
    "{registry_item_3}": "[Extracted code for {registry_item_3}]"

    The answer must be unique, with no multiple options or ambiguous results.
    If the correct {registry_item_1}, {registry_item_2} and  {registry_item_3} cannot be determined due to insufficient or irrelevant information, respond with "NA".
    Do not include any additional outputs or explanations outside the JSON object.
    Your response must strictly follow the specified JSON format to ensure clarity and compliance with the task requirements.'''
    #定義 pTNM（病理分期）三個欄位的語境、檢索 query 與 system_prompt，請模型輸出 { "PT": "...", "PN": "...", "PM": "..." }。


    # # Diagnosis Template - Standalone(TS/H/G)

    # ## Tumor Size

    # In[ ]:


    # TS
    cancer_type = 'lung cancer'
    registry_item = 'tumor size'
    anatomical_system = 'respiratory system (e.g., trachea, main bronchus, lung lobes)'


    # In[ ]:


    query = f'Retrieve the earliest clinical or pathological reports documenting the diagnosis and characterization of primary {cancer_type}. Focus on the {registry_item} within {anatomical_system}. Emphasize documents that highly associate with {registry_item} and the specific tissues or organs examined. Aim to identify detailed information related to the {registry_item}, especially phrases such as "lesion size," "tumor size," or "greatest dimension." Ensure the accurate extraction of measurements along with their corresponding units (e.g., cm, mm). Emphasize reports that provide clear, detailed descriptions of tumor size, greatest dimension, or related terms to support precise identification and assessment.'


    # In[ ]:


    system_prompt = f'''Your task is to accurately identify and confirm the {registry_item} of diagnostic {cancer_type} based on the information provided in a clinical or pathological report. The {registry_item} may refer to specific regions or characteristics relevant to the {anatomical_system}. Base your analysis solely on the document content, considering the document's date and the organs or tissues examined.

    Identify and select all sentences or paragraphs in the case report that mention tumor size. Focus on extracting specific numerical dimensions (e.g., diameter or volume). If no such text is found, output: "tumor size": "NA" in the JSON object.

    Prioritize invasive tumor measurements. Exclude data related to polyps, ulcers, cysts, or metastatic sites.
    When conflicting tumor size data is present, use the following source hierarchy:
    Surgical findings (highest priority)
    Imaging reports
    Microscopic evidence
    Gross examination (lowest priority)
    If the report describes both invasive and non-invasive (in situ) tumors, prioritize paragraphs mentioning invasive tumors, regardless of whether the non-invasive tumors are larger. Record invasive tumor sizes as the primary finding.
    If no invasive tumors are mentioned, identify and select the paragraph that describes the largest non-invasive (in situ) tumor. Use this size as the primary measurement.

    Identify the tumor size from the provided text, focusing on the largest single dimension if three-dimensional measurements are mentioned.
    Retain and explicitly include the unit of measurement (e.g., mm, cm) exactly as stated in the text.
    Provide only the tumor size and its corresponding unit of measurement in the format (e.g., 1.5 cm).
    If no tumor size meeting these criteria is found, output: "tumor size": "NA" in the JSON object.

    Your response must be a single, valid JSON object with the following structure:
    "explain": "[Provide a clear explanation based on the document]",
    "cite": "[Cite relevant passages]",
    "{registry_item}": "[Extracted {registry_item} information]"

    The answer must be unique, with no multiple options or ambiguous results.
    If the correct {registry_item} cannot be determined due to insufficient information or if the content is unrelated to {cancer_type}, respond with "NA".
    Do not include any additional outputs or explanations outside the JSON object.
    Your response must strictly follow the specified JSON format to ensure clarity and compliance with the task requirements.'''
    #定義腫瘤大小任務的 query 與 system_prompt因為 TS 跟其他欄位關聯較弱，通常當「單點任務」。


    # ## Histology

    # In[ ]:


    # H
    cancer_type = 'lung cancer'
    registry_item = 'histology'
    anatomical_system = 'respiratory system (e.g., trachea, main bronchus, lung lobes)'


    # In[ ]:


    query = f'Retrieve the earliest clinical or pathological reports documenting the diagnosis and characterization of primary {cancer_type}. Focus on the {registry_item} within {anatomical_system}. Emphasize documents that highly asscociate with {registry_item} and the specific tissues or organs examined. Ensure the search emphasizes precise and relevant histological details based on the final pathological diagnosis. Limit results to cases where the histopathology code (M-code) follows the format "M" followed by four digits (e.g., "M-8260"). Exclude records that do not exhibit the specified histological or pathological characteristics.'


    # In[ ]:


    system_prompt = f'''Your task is to accurately identify and confirm the {registry_item} of diagnostic {cancer_type} based on the information provided in a clinical or pathological report. The {registry_item} may refer to specific regions or characteristics relevant to the {anatomical_system}. Base your analysis solely on the document content, considering the document's date and the organs or tissues examined.

    Identify {registry_item} using the provided codes:
    8010: Use this code if the histology type is "Carcinoma, NOS".
    8012: Use this code if the histology type is "Large cell carcinoma, NOS".
    8013: Use this code if the histology type is "Large cell neuroendocrine carcinoma" or "Combined large cell neuroendocrine carcinoma".
    8041: Use this code if the histology type is "Small cell neuroendocrine tumors/NET" or "Small cell carcinoma/neuroendocrine tumors (NET Tumors)".
    8070: Use this code if the histology type is "Squamous cell carcinoma, NOS", "Squamous cell carcinoma in situ" or "Squamous cell carcinoma".
    8082: Use this code if the histology type is "Lymphoepithelioma-like carcinoma".
    8140: Use this code if the histology type is "Adenocarcinoma", "Adenocarcinoma in situ", "Adenocarcinoma invasive", "Minimally invasive adenocarcinoma", "Adenocarcinoma NOS", "Non-mucinous adenocarcinoma", "Code adenocarcinoma NOS", "Code adenocarcinoma" or "Invasive adenocarcinoma NOS".
    8230: Use this code if the histology type is "Adenocarcinoma, solid predominant" or "Solid adenocarcinoma/adenocarcinoma, solid predominant", 
    8240: Use this code if the histology type is "Typical carcinoid".
    8250: Use this code if the histology type is "Lepidic adenocarcinoma/adenocarcinoma, lepidic predominant", "Non-mucinous adenocarcinoma (for lung only) in situ", "Non-mucinous adenocarcinoma (for lung only) preinvasive", "Code non-mucinous adenocarcinoma (for lung only) preinvasive" or "Code non-mucinous adenocarcinoma (for lung only) in situ".8253: Use this code if the histology type is "Mucinous adenocarcinoma", "Mucinous carcinoma/adenocarcinoma (for lung only) behavior unknown/not documented", "Mucinous carcinoma/adenocarcinoma (for lung only) invasive", "Mucinous carcinoma/adenocarcinoma (for lung only) preinvasive", "Mucinous carcinoma/adenocarcinoma (for lung only) in situ", "Code mucinous adenocarcinoma (for lung only) behavior unknown/not documented", "Code mucinous adenocarcinoma (for lung only) invasive", "Code mucinous adenocarcinoma (for lung only) preinvasive" or "Code mucinous adenocarcinoma (for lung only) in situ".
    8256: Use this code if the histology type is "Non-mucinous carcinoma/adenocarcinoma (for lung only) microinvasive", "Non-mucinous carcinoma/adenocarcinoma (for lung only) minimally invasive", "Code non-mucinous adenocarcinoma (for lung only) microinvasive" or "Code non-mucinous adenocarcinoma (for lung only) minimally invasive".
    8260: Use this code if the histology type is "Adenocarcinoma, papillary predominant" or "Papillary adenocarcinoma/adenocarcinoma, papillary predominant".
    8265: Use this code if the histology type is "Adenocarcinoma, micropapillary predominant" or "Micropapillary adenocarcinoma/adenocarcinoma, micropapillary predominant".
    8430: Use this code if the histology type is "Mucoepidermoid carcinoma".
    8551: Use this code if the histology type is "Adenocarcinomas (CAP Terminology) adenocarcinoma, acinar predominant", "Acinar adenocarcinoma" or "Acinar adenocarcinoma / Adenocarcinoma, acinar predominant".
    8560: Use this code if the histology type is "Adenosquamous carcinoma".
    8980: Use this code if the histology type is "Carcinosarcoma, NOS".

    Histology codes (M-codes) are formatted as "M-XXXX" (e.g., M-8260).
    Carefully review all relevant pathology reports to document the correct histology code based on the final pathological diagnosis.

    Your response must be a single, valid JSON object with the following structure:
    "explain": "[Provide a clear explanation based on the document]",
    "cite": "[Cite relevant passages]",
    "{registry_item}": "[Extracted {registry_item} information]"

    The answer must be unique, with no multiple options or ambiguous results.
    If the correct {registry_item} cannot be determined due to insufficient information or if the content is unrelated to {cancer_type}, respond with "NA".
    Do not include any additional outputs or explanations outside the JSON object.
    Your response must strictly follow the specified JSON format to ensure clarity and compliance with the task requirements.'''
    #定義 HISTOLOGY（ICD-O-3 組織型）抽取規則與輸出格式


    # ## Grade Pathological

    # In[ ]:


    # G
    cancer_type = 'lung cancer'
    registry_item = 'grade pathological'
    anatomical_system = 'respiratory system (e.g., trachea, main bronchus, lung lobes)'


    # In[ ]:


    query = f'Retrieve the earliest clinical or pathological reports documenting the diagnosis and characterization of primary {cancer_type}. Focus on {registry_item} within the {anatomical_system}. Prioritize documents closely associated with {registry_item} and the specific tissues or organs examined. Ensure the search emphasizes detailed and accurate grade pathological findings based on the primary site, as confirmed through microscopic examination (pathology or cytology).'


    # In[ ]:


    system_prompt = f'''Your task is to accurately identify and confirm the {registry_item} of diagnostic {cancer_type} based on the information provided in a clinical or pathological report. The {registry_item} may refer to specific regions or characteristics relevant to the {anatomical_system}. Base your analysis solely on the document content, considering the document's date and the organs or tissues examined.

    Identify {registry_item} using the provided codes:
    1: Use this code if the grade is "Well differentiated (low grade)" or if the histologic code is "8240" with a Mitotic count (per 10 HPF) less than 2 AND a Ki-67 index (%) less than 3.
    2: Use this code if the grade is "Moderately differentiated (low grade)" or if the histologic code is "8249" with a Mitotic count (per 10 HPF) equal to 2-20 OR a Ki-67 index (%) equal to 3-20.
    3: Use this code if the grade is "Poorly differentiated (high grade)" or if the histologic code is "8041", "8045" or "8013" with a Mitotic count (per 10 HPF) greater than 20 OR a Ki-67 index (%) greater than 20.
    9: Use this code if the grade is "Differentiation/grading unclear, medical history not documented", "No grading/differentiation assessed prior to initial treatment", "Diagnosis of cancer confirmed post-surgery", "Grade cannot be assessed (GX)" or "Unknown".

    Grading/differentiation must be coded based only on reports from the primary site confirmed via microscopic examination (pathological or cytological). Do not use grading/differentiation from metastatic or recurrent sites, even if the histological type includes grading/differentiation.
    If an excisional biopsy was performed at the primary site and subsequent tumor resection revealed no residual tumor, use the grading/differentiation from the excisional biopsy.
    If the primary site is unknown, code as "9" (grading/differentiation unclear).
    If there are multiple codes assigned, use the highest code as the final result for coding.
    The value in "Histologic grade:" is usually the code to use for patient classification.
    For cases with neo-adjuvant treatment prior to surgery, use the post-surgery tumor tissue pathology grade.
    If the lesion includes both in situ and invasive components, use the grade/differentiation of the invasive component. If the invasive grade/differentiation is unclear, code as "9".
    Generally, in situ carcinomas do not have grading. However, if the in situ tumor lesion includes a described grade/differentiation, this can be used for coding.

    Your response must be a single, valid JSON object with the following structure:
    "explain": "[Provide a clear explanation based on the document]",
    "cite": "[Cite relevant passages]",
    "{registry_item}": "[Extracted {registry_item} information]"

    The answer must be unique, with no multiple options or ambiguous results.
    If the correct {registry_item} cannot be determined due to insufficient information or if the content is unrelated to {cancer_type}, respond with "NA".
    Do not include any additional outputs or explanations outside the JSON object.
    Your response must strictly follow the specified JSON format to ensure clarity and compliance with the task requirements.'''
    #定義 GRADE_P（病理分級）的 query 與 system_prompt。


    # # VectorStoreIndex
    # #將每位病人的報告轉成向量、可檢索，供後續 LLM 進行問答抽取欄位

    # In[ ]:


    from llama_index.core import PromptTemplate
    #from llama_index.llms.huggingface import HuggingFaceLLM
    from llama_index.llms.huggingface.base import HuggingFaceLLM
    import torch
    from transformers import BitsAndBytesConfig

    # LLM model
    selected_model = "deepseek-ai/DeepSeek-R1-Distill-Llama-70B"

    # Reranker model
    reranker_model = "BAAI/bge-reranker-v2-m3"

    system_prompt = system_prompt

    # DeepSeek-R1
    query_wrapper_prompt = PromptTemplate(
        "<｜begin_of_sentence｜>" + system_prompt + "<｜User｜>{query_str}<｜Assistant｜>"
    )

    # Quantization
    quantization_config = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_compute_dtype=torch.float16,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_use_double_quant=True,
    )

    # LLaMA-3.x and DeepSeek-R1
    doc_idx_llm = HuggingFaceLLM(
        context_window=120000,
        max_new_tokens=8000,
        generate_kwargs={"do_sample":False},
        tokenizer_name=selected_model,
        model_name=selected_model,
        device_map="auto", 
        system_prompt = system_prompt,   
        query_wrapper_prompt=query_wrapper_prompt,
        model_kwargs={"quantization_config": quantization_config}
    )


    # 設定主力 LLM 與量化選項：
    # - selected_model: deepseek-ai/DeepSeek-R1-Distill-Llama-70B（具思考風格，輸出常含 <think>）
    # - reranker_model: BAAI/bge-reranker-v2-m3（可選，用於重排序檢索結果）
    # - BitsAndBytes 4-bit 量化：降低記憶體使用量
    # 將 system_prompt 包成 PromptTemplate，交由 HuggingFaceLLM 使用。




    # # Embeddings

    # In[ ]:


    #from llama_index.embeddings.huggingface import HuggingFaceEmbedding
    from llama_index.embeddings.huggingface.base import HuggingFaceEmbedding


    embed_model = HuggingFaceEmbedding(model_name='BAAI/bge-m3') # Mistral-7B and LLaMA-3


    # In[ ]:


    from llama_index.core import Settings

    Settings.llm = doc_idx_llm
    Settings.embed_model = embed_model

    # [Cell 37–39]
    # 建立文件向量化模型：BAAI/bge-m3（多語 + 多模態向量空間家族）
    # 設定 LlamaIndex 全域預設：
    # - Settings.llm：文件→查詢流程的 LLM
    # - Settings.embed_model：向量化用 embedding 模型
    # 讓後續建立索引與查詢時自動套用這些設定。


    # # Primary site and Laterality
    # #後處理函式、寫檔與評估、反思工作流、與批次主程式

    # In[ ]:


    def primary_site_laterality_post_processing (id, generated_text, patients_predict, top_k, think_text):
        json_pattern = r'{([^}]*)}'
        if think_text == 'NA':
            try:
                all_json_text = re.findall(json_pattern, generated_text)
                if len(all_json_text) > 1:
                    patients_predict[id]['CASITE'] = 'NA'
                    patients_predict[id]['CASITE_ACTUAL'] = ','.join(patients_label[id]['CASITE'])
                    patients_predict[id]['LATERALITY'] = 'NA'
                    patients_predict[id]['LATERALITY_ACTUAL'] = ','.join(patients_label[id]['LATERALITY'])
                    patients_predict[id]['EXPLAIN'] = 'NA'
                    patients_predict[id]['CITE'] = 'NA'    
                else:
                    json_text = f'{{{all_json_text[-1]}}}'
                    response_json = json.loads(json_text)
            except:
                patients_predict[id]['CASITE'] = 'NA'
                patients_predict[id]['CASITE_ACTUAL'] = ','.join(patients_label[id]['CASITE'])
                patients_predict[id]['LATERALITY'] = 'NA'
                patients_predict[id]['LATERALITY_ACTUAL'] = ','.join(patients_label[id]['LATERALITY'])
                patients_predict[id]['EXPLAIN'] = 'NA'
                patients_predict[id]['CITE'] = 'NA'      
            try:
                patients_predict[id]['CASITE'] =  response_json['primary site'].strip()
                patients_predict[id]['CASITE_ACTUAL'] = ','.join(patients_label[id]['CASITE'])
            except:
                patients_predict[id]['CASITE'] = 'NA'
                patients_predict[id]['CASITE_ACTUAL'] = ','.join(patients_label[id]['CASITE'])
            try: 
                patients_predict[id]['LATERALITY'] = response_json['laterality'].strip()
                patients_predict[id]['LATERALITY_ACTUAL'] = ','.join(patients_label[id]['LATERALITY'])
            except:
                patients_predict[id]['LATERALITY'] = 'NA'
                patients_predict[id]['LATERALITY_ACTUAL'] = ','.join(patients_label[id]['LATERALITY'])
            try:
                patients_predict[id]['EXPLAIN'] = response_json['explain'].strip()
            except:
                patients_predict[id]['EXPLAIN'] = 'NA'
            try:
                patients_predict[id]['CITE'] = response_json['cite'].strip()
            except:
                patients_predict[id]['CITE'] = 'NA'
        else:
            try:
                all_json_text = re.findall(json_pattern, generated_text)
                if len(all_json_text) > 1:
                    patients_predict[id]['CASITE'] = 'NA'
                    patients_predict[id]['CASITE_ACTUAL'] = ','.join(patients_label[id]['CASITE'])
                    patients_predict[id]['LATERALITY'] = 'NA'
                    patients_predict[id]['LATERALITY_ACTUAL'] = ','.join(patients_label[id]['LATERALITY'])
                    patients_predict[id]['THINK'] = 'NA'
                    patients_predict[id]['EXPLAIN'] = 'NA'
                    patients_predict[id]['CITE'] = 'NA'    
                else:
                    json_text = f'{{{all_json_text[-1]}}}'
                    response_json = json.loads(json_text)
            except:
                patients_predict[id]['CASITE'] = 'NA'
                patients_predict[id]['CASITE_ACTUAL'] = ','.join(patients_label[id]['CASITE'])
                patients_predict[id]['LATERALITY'] = 'NA'
                patients_predict[id]['LATERALITY_ACTUAL'] = ','.join(patients_label[id]['LATERALITY'])
                patients_predict[id]['THINK'] = 'NA'
                patients_predict[id]['EXPLAIN'] = 'NA'
                patients_predict[id]['CITE'] = 'NA'      
            try:
                patients_predict[id]['CASITE'] =  response_json['primary site'].strip()
                patients_predict[id]['CASITE_ACTUAL'] = ','.join(patients_label[id]['CASITE'])
            except:
                patients_predict[id]['CASITE'] = 'NA'
                patients_predict[id]['CASITE_ACTUAL'] = ','.join(patients_label[id]['CASITE'])
            try: 
                patients_predict[id]['LATERALITY'] = response_json['laterality'].strip()
                patients_predict[id]['LATERALITY_ACTUAL'] = ','.join(patients_label[id]['LATERALITY'])
            except:
                patients_predict[id]['LATERALITY'] = 'NA'
                patients_predict[id]['LATERALITY_ACTUAL'] = ','.join(patients_label[id]['LATERALITY'])
            try:
                patients_predict[id]['THINK'] = think_text
            except:
                patients_predict[id]['THINK'] = 'NA'
            try:
                patients_predict[id]['EXPLAIN'] = response_json['explain'].strip()
            except:
                patients_predict[id]['EXPLAIN'] = 'NA'
            try:
                patients_predict[id]['CITE'] = response_json['cite'].strip()
            except:
                patients_predict[id]['CITE'] = 'NA'
        for i in range (top_k):
            node = 'SOURCE_NODES_' + str(i+1)
            try:
                patients_predict[id][node] = dict()
                patients_predict[id][node]['metadata'] = response.source_nodes[i].metadata
                patients_predict[id][node]['score'] = response.source_nodes[i].score
                patients_predict[id][node]['text'] = response.source_nodes[i].text
            except:
                patients_predict[id][node] = dict()
                patients_predict[id][node]['metadata'] = 'NA'
                patients_predict[id][node]['score'] = 'NA'
                patients_predict[id][node]['text'] = 'NA'
                
        # primary site and laterality code
        patients_predict[id]['CASITE'] = patients_predict[id]['CASITE'].split(':')[0].strip()
        patients_predict[id]['LATERALITY'] = patients_predict[id]['LATERALITY'].split(':')[0].strip()
        return patients_predict
    # [Cell 41] 後處理：PS/L
    # - 從 LLM 回覆中抓取單一 JSON；解析欄位：primary site / laterality / explain / cite
    # - 正規化：CASITE、LATERALITY 只留代碼本體（冒號左側）
    # - 保留檢索來源 SOURCE_NODES_i（text/score/metadata），方便追溯。
    # - 失敗或多個 JSON → 回 NA。


    # In[ ]:


    def write_primary_site_laterality(model_name, reranker, reflection, top_k, patients_predict, beta=1):
        if (reranker==True and reflection==True):
            write_path = f'CSBJ_KMUH_LungCancer_primary_site_laterality_{model_name}_k{top_k*2}_rerank_t{top_k}_reflection_nocot_compact.jsonl'
        elif (reranker==False and reflection==True):
            write_path = f'CSBJ_KMUH_LungCancer_primary_site_laterality_{model_name}_k{top_k}_reflection_nocot_compact.jsonl'
        elif (reranker==True and reflection==False):
            write_path = f'CSBJ_KMUH_LungCancer_primary_site_laterality_{model_name}_k{top_k*2}_rerank_t{top_k}_nocot_compact.jsonl'
        else:
            write_path = f'CSBJ_KMUH_LungCancer_primary_site_laterality_{model_name}_k{top_k}_nocot_compact.jsonl'
        with jsonlines.open(write_path, mode='w') as w:
            for k,v in patients_predict.items():
                w.write(dict([(k, v)]))

        primary_site_tp, primary_site_fp, primary_site_fn = 0, 0, 0
        laterality_tp, laterality_fp, laterality_fn = 0, 0, 0
        
        for k,v in patients_label.items():
            primary_site_predict = patients_predict[k]['CASITE'].split(',')
            primary_site_actual = v['CASITE']
            primary_site_predict = [item.upper() for item in primary_site_predict]
            primary_site_actual = [item.upper() for item in primary_site_actual]
            
            count_primary_site_in_actual = len(set(primary_site_predict) & set(primary_site_actual))
            count_primary_site_in_NA = len(set(primary_site_predict) & set(['NA', 'N/A']))
            count_primary_site_not_in_actual = len(primary_site_predict) - count_primary_site_in_actual - count_primary_site_in_NA
        
            if  count_primary_site_in_actual > 0:
                primary_site_tp += count_primary_site_in_actual
            if  count_primary_site_in_NA > 0 :
                primary_site_fn += count_primary_site_in_NA
            if  count_primary_site_not_in_actual > 0:
                primary_site_fp += count_primary_site_not_in_actual
        
        for k,v in patients_label.items():
            laterality_predict = patients_predict[k]['LATERALITY'].split(',')
            laterality_actual = v['LATERALITY']
        
            count_laterality_in_actual = len(set(laterality_predict) & set(laterality_actual))
            count_laterality_in_NA = len(set(laterality_predict) & set(['NA', 'N/A']))
            count_laterality_not_in_actual = len(laterality_predict) - count_laterality_in_actual - count_laterality_in_NA
        
            if count_laterality_in_actual > 0:
                laterality_tp += count_laterality_in_actual
            if count_laterality_in_NA > 0:
                laterality_fn += count_laterality_in_NA
            if count_laterality_not_in_actual > 0:
                laterality_fp += count_laterality_not_in_actual

        if primary_site_tp == 0:
            primary_site_precision = 0
            primary_site_recall = 0
            primary_site_fscore = 0
        else:
            primary_site_precision = primary_site_tp/(primary_site_tp+primary_site_fp)
            primary_site_recall = primary_site_tp/(primary_site_tp+primary_site_fn)
            primary_site_fscore = (1+beta**2)*primary_site_precision*primary_site_recall/((beta**2)*primary_site_precision+primary_site_recall)

        if laterality_tp == 0:
            laterality_precision = 0
            laterality_recall = 0
            laterality_fscore = 0
        else:
            laterality_precision = laterality_tp/(laterality_tp+laterality_fp)
            laterality_recall = laterality_tp/(laterality_tp+laterality_fn)
            laterality_fscore = (1+beta**2)*laterality_precision*laterality_recall/((beta**2)*laterality_precision+laterality_recall)

        if (reranker==True and reflection==True):
            write_path = write_path = f'CSBJ_KMUH_LungCancer_primary_site_laterality_{model_name}_b{beta}_k{top_k*2}_rerank_t{top_k}_reflection_nocot_compact_eval.txt'
        elif (reranker==False and reflection==True):
            write_path = f'CSBJ_KMUH_LungCancer_primary_site_laterality_{model_name}_b{beta}_k{top_k}_reflection_nocot_compact_eval.txt'
        elif (reranker==True and reflection==False):
            write_path = f'CSBJ_KMUH_LungCancer_primary_site_laterality_{model_name}_b{beta}_k{top_k*2}_rerank_t{top_k}_nocot_compact_eval.txt'
        else:
            write_path = f'CSBJ_KMUH_LungCancer_primary_site_laterality_{model_name}_b{beta}_k{top_k}_nocot_compact_eval.txt'
    
        with open(write_path, 'w', encoding='utf-8') as w:
            w.write('Primary site\n')
            w.write(f'\tPrecision: {round(primary_site_precision, 4)}\n')
            w.write(f'\tRecall: {round(primary_site_recall, 4)}\n')
            w.write(f'\tF-score: {round(primary_site_fscore, 4)}\n')
            
            w.write('\nLaterality\n')
            w.write(f'\tPrecision: {round(laterality_precision, 4)}\n')
            w.write(f'\tRecall: {round(laterality_recall, 4)}\n')
            w.write(f'\tF-score: {round(laterality_fscore, 4)}\n')
        
        print('Primary site\n')
        print(f'Precision: {round(primary_site_precision, 4)}')
        print(f'Recall: {round(primary_site_recall, 4)}')
        print(f'F-score: {round(primary_site_fscore, 4)}')
        
        print('\nLaterality\n')
        print(f'Precision: {round(laterality_precision, 4)}')
        print(f'Recall: {round(laterality_recall, 4)}')
        print(f'F-score: {round(laterality_fscore, 4)}\n')
        
    # [Cell 42] 輸出與評估：PS/L
    # - 輸出 .jsonl：每位病人的預測（含 EXPLAIN/CITE/SOURCE_NODES）
    # - 以集合比對 gold vs pred → TP/FP/FN，計算 Precision/Recall/F1
    # - 另輸出 *eval.txt（帶上 reranker/reflection/top_k 設定於檔名）


    # In[ ]:


    def ReflectionWorkflow(query_engine, query, wrong_output, max_retries=3):
        previous_output = wrong_output
        for i in range(max_retries):
            reflection_prompt = """
            Your task is to accurately extract {registry_item_1} and {registry_item_2} information for {cancer_type} from the provided input. The response must be unique, precise, and free of ambiguities, ensuring there are no multiple options or unclear elements.
            The output must be a single, valid JSON object with no additional text, explanations, or alternative options. If the required {registry_item_1} and {registry_item_2} information is not available in the input, return a JSON object explicitly indicating their unavailability. Additionally, suggest consulting another report that may contain the necessary registry items.
            Previously, an incorrect response was generated as follows:
            {wrong_answer}
            Ensure the corrected response strictly adheres to the required format, avoiding any extraneous text, explanations, or repeated schema elements.
            """
            # print(f'retry {i+1}')
            reflection_prompt = reflection_prompt.format(
                wrong_answer=previous_output,
                registry_item_1 = registry_item_1,
                registry_item_2 = registry_item_2,
                cancer_type = cancer_type,
            )
            prompt = query
            prompt += reflection_prompt
            # print(f'before reflection: {reflection_prompt}\n')
            response = query_engine.query(prompt)
            json_pattern = r'{([^}]*)}'
            generated_text = str(response)
            previous_output = generated_text
            # print(f'after reflection: {generated_text}\n')
            try:
                all_json_text = re.findall(json_pattern, generated_text)
                if len(all_json_text) > 1:
                    continue
                json_text = f'{{{all_json_text[-1]}}}'
                response_json = json.loads(json_text)
                flag = False
                for code in response_json.values():
                    if code == 'NA':
                        flag = True
                        break
                if flag == False:
                    break
            except:
                pass
        return generated_text

    # [Cell 43] 反思機制：PS/L
    # - 若輸出含 NA 或不合規則，帶錯誤訊息進反思提示，再詢問 LLM
    # - 強制單一 JSON 輸出；預設最多嘗試 3 次


    # In[ ]:


    '''
    CSBJ KMUH
    Lung Cancer
    '''
    import json
    from tqdm.notebook import tqdm
    from llama_index.core import VectorStoreIndex
    #from llama_index.postprocessor.flag_embedding_reranker import FlagEmbeddingReranker
    from llama_index.postprocessor.flag_embedding_reranker.base import FlagEmbeddingReranker


    '''
    rerank (sim_rerank = 10_5; 20_10; 30_15)
    '''
    top_k_list = [5] # number of source nodes
    model_name = selected_model.split('/')[-1].strip()

    #reflection
    for item in top_k_list:
        patients_predict = dict()
        top_k = item
        print(f'[Current config]')
        print(f'LLM: {model_name}')
        print(f'Reranker: False')
        print(f'Reflection: True')
        print(f'Retrieve Top-k: {top_k}')
        for id, docs in tqdm(patients.items()):
            patients_predict[id] = dict()        
            index = VectorStoreIndex.from_documents(docs)
            query_engine = index.as_query_engine(similarity_top_k=top_k, response_mode="compact")  # querying        
            response = query_engine.query(query)
            if 'DeepSeek-R1' in model_name:
                generated_text = re.sub(r".*?</think>", "", str(response), flags=re.DOTALL)
                think_text = str(response).replace(generated_text, '')
            else:
                generated_text = str(response)
                think_text = 'NA'
            patients_predict = primary_site_laterality_post_processing(id, generated_text, patients_predict, item, think_text) # querying    
            if ((patients_predict[id]['CASITE'] == 'NA') or (patients_predict[id]['LATERALITY'] == 'NA')):
                generated_text = ReflectionWorkflow(query_engine, query, generated_text)
                patients_predict = primary_site_laterality_post_processing(id, generated_text, patients_predict, item, think_text) # querying
        write_primary_site_laterality(model_name, False, True, item, patients_predict)

    # [Cell 44] 主流程：PS/L
    # - 依病人文件建索引 → query_engine.query(query)
    # - DeepSeek 可能含 <think>：拆出 think_text + final
    # - 後處理 → 若 NA 則觸發反思再後處理
    # - 輸出預測與評估指標


    # # Node Examined and Node Positive
    # #後處理、寫檔與評估、反思工作流與主程式

    # In[ ]:


    def node_examined_positive_post_processing (id, generated_text, patients_predict, top_k, think_text):
        if think_text == 'NA':
            if generated_text == 'Empty Response':
                patients_predict[id]['NODE_EXAMINED'] = '00'
                patients_predict[id]['NODE_EXAMINED_ACTUAL'] = ','.join(patients_label[id]['NODE_EXAMINED'])
                patients_predict[id]['NODE_POSITIVE'] = '98'
                patients_predict[id]['NODE_POSITIVE_ACTUAL'] = ','.join(patients_label[id]['NODE_POSITIVE'])
                patients_predict[id]['EXPLAIN'] = 'The information provided lacks sufficient details to determine the examination and positive of regional lymph nodes for lung cancer.'
                patients_predict[id]['CITE'] = 'The report lacks information regarding the examination and positive of regional lymph nodes.'
            else:
                json_pattern = r'{([^}]*)}'
                try:
                    all_json_text = re.findall(json_pattern, generated_text)
                    if len(all_json_text) > 1:
                        patients_predict[id]['NODE_EXAMINED'] = 'NA'
                        patients_predict[id]['NODE_EXAMINED_ACTUAL'] = ','.join(patients_label[id]['NODE_EXAMINED'])
                        patients_predict[id]['NODE_POSITIVE'] = 'NA'
                        patients_predict[id]['NODE_POSITIVE_ACTUAL'] = ','.join(patients_label[id]['NODE_POSITIVE'])
                        patients_predict[id]['EXPLAIN'] = 'NA'
                        patients_predict[id]['CITE'] = 'NA'    
                    else:
                        json_text = f'{{{all_json_text[-1]}}}'
                        response_json = json.loads(json_text)
                except:
                    patients_predict[id]['NODE_EXAMINED'] = 'NA'
                    patients_predict[id]['NODE_EXAMINED_ACTUAL'] = ','.join(patients_label[id]['NODE_EXAMINED'])
                    patients_predict[id]['NODE_POSITIVE'] = 'NA'
                    patients_predict[id]['NODE_POSITIVE_ACTUAL'] = ','.join(patients_label[id]['NODE_POSITIVE'])
                    patients_predict[id]['EXPLAIN'] = 'NA'
                    patients_predict[id]['CITE'] = 'NA'      
                try:
                    patients_predict[id]['NODE_EXAMINED'] =  response_json['regional lymph nodes examined'].strip()
                    patients_predict[id]['NODE_EXAMINED_ACTUAL'] = ','.join(patients_label[id]['NODE_EXAMINED'])
                except:
                    patients_predict[id]['NODE_EXAMINED'] = 'NA'
                    patients_predict[id]['NODE_EXAMINED_ACTUAL'] = ','.join(patients_label[id]['NODE_EXAMINED'])
                try: 
                    patients_predict[id]['NODE_POSITIVE'] = response_json['regional lymph nodes positive'].strip()
                    patients_predict[id]['NODE_POSITIVE_ACTUAL'] = ','.join(patients_label[id]['NODE_POSITIVE'])
                except:
                    patients_predict[id]['NODE_POSITIVE'] = 'NA'
                    patients_predict[id]['NODE_POSITIVE_ACTUAL'] = ','.join(patients_label[id]['NODE_POSITIVE'])
                try:
                    patients_predict[id]['EXPLAIN'] = response_json['explain'].strip()
                except:
                    patients_predict[id]['EXPLAIN'] = 'NA'
                try:
                    patients_predict[id]['CITE'] = response_json['cite'].strip()
                except:
                    patients_predict[id]['CITE'] = 'NA'
        else:
            if generated_text == 'Empty Response':
                    patients_predict[id]['NODE_EXAMINED'] = '00'
                    patients_predict[id]['NODE_EXAMINED_ACTUAL'] = ','.join(patients_label[id]['NODE_EXAMINED'])
                    patients_predict[id]['NODE_POSITIVE'] = '98'
                    patients_predict[id]['NODE_POSITIVE_ACTUAL'] = ','.join(patients_label[id]['NODE_POSITIVE'])
                    patients_predict[id]['THINK'] = 'NA'
                    patients_predict[id]['EXPLAIN'] = 'The information provided lacks sufficient details to determine the examination and positive of regional lymph nodes for lung cancer.'
                    patients_predict[id]['CITE'] = 'The report lacks information regarding the examination and positive of regional lymph nodes.'
            else:
                json_pattern = r'{([^}]*)}'
                try:
                    all_json_text = re.findall(json_pattern, generated_text)
                    if len(all_json_text) > 1:
                        patients_predict[id]['NODE_EXAMINED'] = 'NA'
                        patients_predict[id]['NODE_EXAMINED_ACTUAL'] = ','.join(patients_label[id]['NODE_EXAMINED'])
                        patients_predict[id]['NODE_POSITIVE'] = 'NA'
                        patients_predict[id]['NODE_POSITIVE_ACTUAL'] = ','.join(patients_label[id]['NODE_POSITIVE'])
                        patients_predict[id]['THINK'] = 'NA'
                        patients_predict[id]['EXPLAIN'] = 'NA'
                        patients_predict[id]['CITE'] = 'NA'    
                    else:
                        json_text = f'{{{all_json_text[-1]}}}'
                        response_json = json.loads(json_text)
                except:
                    patients_predict[id]['NODE_EXAMINED'] = 'NA'
                    patients_predict[id]['NODE_EXAMINED_ACTUAL'] = ','.join(patients_label[id]['NODE_EXAMINED'])
                    patients_predict[id]['NODE_POSITIVE'] = 'NA'
                    patients_predict[id]['NODE_POSITIVE_ACTUAL'] = ','.join(patients_label[id]['NODE_POSITIVE'])
                    patients_predict[id]['THINK'] = 'NA'
                    patients_predict[id]['EXPLAIN'] = 'NA'
                    patients_predict[id]['CITE'] = 'NA'      
                try:
                    patients_predict[id]['NODE_EXAMINED'] =  response_json['regional lymph nodes examined'].strip()
                    patients_predict[id]['NODE_EXAMINED_ACTUAL'] = ','.join(patients_label[id]['NODE_EXAMINED'])
                except:
                    patients_predict[id]['NODE_EXAMINED'] = 'NA'
                    patients_predict[id]['NODE_EXAMINED_ACTUAL'] = ','.join(patients_label[id]['NODE_EXAMINED'])
                try: 
                    patients_predict[id]['NODE_POSITIVE'] = response_json['regional lymph nodes positive'].strip()
                    patients_predict[id]['NODE_POSITIVE_ACTUAL'] = ','.join(patients_label[id]['NODE_POSITIVE'])
                except:
                    patients_predict[id]['NODE_POSITIVE'] = 'NA'
                    patients_predict[id]['NODE_POSITIVE_ACTUAL'] = ','.join(patients_label[id]['NODE_POSITIVE'])
                try:
                    patients_predict[id]['THINK'] = think_text
                except:
                    patients_predict[id]['THINK'] = 'NA'
                try:
                    patients_predict[id]['EXPLAIN'] = response_json['explain'].strip()
                except:
                    patients_predict[id]['EXPLAIN'] = 'NA'
                try:
                    patients_predict[id]['CITE'] = response_json['cite'].strip()
                except:
                    patients_predict[id]['CITE'] = 'NA'
        for i in range (top_k):
            node = 'SOURCE_NODES_' + str(i+1)
            try:
                patients_predict[id][node] = dict()
                patients_predict[id][node]['metadata'] = response.source_nodes[i].metadata
                patients_predict[id][node]['score'] = response.source_nodes[i].score
                patients_predict[id][node]['text'] = response.source_nodes[i].text
            except:
                patients_predict[id][node] = dict()
                patients_predict[id][node]['metadata'] = 'NA'
                patients_predict[id][node]['score'] = 'NA'
                patients_predict[id][node]['text'] = 'NA'
                
        # node examined and node positive
        if len(str(patients_predict[id]['NODE_EXAMINED'])) == 1:
            patients_predict[id]['NODE_EXAMINED'] = '0' + str(patients_predict[id]['NODE_EXAMINED'])
        
        if len(str(patients_predict[id]['NODE_POSITIVE'])) == 1:
            patients_predict[id]['NODE_POSITIVE'] = '0' + str(patients_predict[id]['NODE_POSITIVE'])
        return patients_predict
    # [Cell 46] 後處理：NE/NP
    # - 解析 LLM JSON，抽 examined/positive 兩欄
    # - 轉換成對應代碼（00/01–89/95/96/97/98）
    # - 保存檢索來源節點以供追溯


    # In[ ]:


    def write_node_examined_positive(model_name, keywords_filter, reranker, reflection, top_k, patients_predict, beta=1):
        conditions = {
        (True, True, True): f'CSBJ_KMUH_LungCancer_node_examined_positive_{model_name}_k{top_k*2}_rerank_t{top_k}_filter_keywords_reflection_nocot_compact.jsonl',
        (False, True, True): f'CSBJ_KMUH_LungCancer_node_examined_positive_{model_name}_k{top_k*2}_rerank_t{top_k}_filter_reflection_nocot_compact.jsonl',
        (True, False, True): f'CSBJ_KMUH_LungCancer_node_examined_positive_{model_name}_k{top_k}_filter_keywords_reflection_nocot_compact.jsonl',
        (False, False, True): f'CSBJ_KMUH_LungCancer_node_examined_positive_{model_name}_k{top_k}_filter_reflection_nocot_compact.jsonl',
        (True, True, False): f'CSBJ_KMUH_LungCancer_node_examined_positive_{model_name}_k{top_k*2}_rerank_t{top_k}_filter_keywords_nocot_compact.jsonl',
        (False, True, False): f'CSBJ_KMUH_LungCancer_node_examined_positive_{model_name}_k{top_k*2}_rerank_t{top_k}_filter_nocot_compact.jsonl',
        (True, False, False): f'CSBJ_KMUH_LungCancer_node_examined_positive_{model_name}_k{top_k}_filter_keywords_nocot_compact.jsonl',
        (False, False, False ): f'CSBJ_KMUH_LungCancer_node_examined_positive_{model_name}_k{top_k}_filter_nocot_compact.jsonl'
        }
        write_path = conditions.get((keywords_filter, reranker, reflection))
        with jsonlines.open(write_path, mode='w') as w:
            for k,v in patients_predict.items():
                w.write(dict([(k, v)]))

        nodes_examined_tp, nodes_examined_fp, nodes_examined_fn = 0, 0, 0
        nodes_positive_tp, nodes_positive_fp, nodes_positive_fn = 0, 0, 0
        
        for k,v in patients_label.items():
            nodes_examined_predict = patients_predict[k]['NODE_EXAMINED'].split(',')
            nodes_examined_actual = v['NODE_EXAMINED']
            nodes_examined_predict = [item.upper() for item in nodes_examined_predict]
            nodes_examined_actual = [item.upper() for item in nodes_examined_actual]
            
            count_nodes_examined_in_actual = len(set(nodes_examined_predict) & set(nodes_examined_actual))
            count_nodes_examined_in_NA = len(set(nodes_examined_predict) & set(['NA', 'N/A']))
            count_nodes_examined_not_in_actual = len(nodes_examined_predict) - count_nodes_examined_in_actual - count_nodes_examined_in_NA
        
            if  count_nodes_examined_in_actual > 0:
                nodes_examined_tp += count_nodes_examined_in_actual
            if  count_nodes_examined_in_NA > 0 :
                nodes_examined_fn += count_nodes_examined_in_NA
            if  count_nodes_examined_not_in_actual > 0:
                nodes_examined_fp += count_nodes_examined_not_in_actual
        
        for k,v in patients_label.items():
            nodes_positive_predict = patients_predict[k]['NODE_POSITIVE'].split(',')
            nodes_positive_actual = v['NODE_POSITIVE']
        
            count_nodes_positive_in_actual = len(set(nodes_positive_predict) & set(nodes_positive_actual))
            count_nodes_positive_in_NA = len(set(nodes_positive_predict) & set(['NA', 'N/A']))
            count_nodes_positive_not_in_actual = len(nodes_positive_predict) - count_nodes_positive_in_actual - count_nodes_positive_in_NA
        
            if count_nodes_positive_in_actual > 0:
                nodes_positive_tp += count_nodes_positive_in_actual
            if count_nodes_positive_in_NA > 0:
                nodes_positive_fn += count_nodes_positive_in_NA
            if count_nodes_positive_not_in_actual > 0:
                nodes_positive_fp += count_nodes_positive_not_in_actual

        if nodes_examined_tp == 0:
            nodes_examined_precision = 0
            nodes_examined_recall = 0
            nodes_examined_fscore = 0
        else:
            nodes_examined_precision = nodes_examined_tp/(nodes_examined_tp+nodes_examined_fp)
            nodes_examined_recall = nodes_examined_tp/(nodes_examined_tp+nodes_examined_fn)
            nodes_examined_fscore = (1+beta**2)*nodes_examined_precision*nodes_examined_recall/((beta**2)*nodes_examined_precision+nodes_examined_recall)

        if nodes_positive_tp == 0:
            nodes_positive_precision = 0
            nodes_positive_recall = 0
            nodes_positive_fscore = 0
        else:
            nodes_positive_precision = nodes_positive_tp/(nodes_positive_tp+nodes_positive_fp)
            nodes_positive_recall = nodes_positive_tp/(nodes_positive_tp+nodes_positive_fn)
            nodes_positive_fscore = (1+beta**2)*nodes_positive_precision*nodes_positive_recall/((beta**2)*nodes_positive_precision+nodes_positive_recall)

        conditions = {
        (True, True, True): f'CSBJ_KMUH_LungCancer_node_examined_positive_{model_name}_b{beta}_k{top_k*2}_rerank_t{top_k}_filter_keywords_reflection_nocot_compact_eval.txt',
        (False, True, True): f'CSBJ_KMUH_LungCancer_node_examined_positive_{model_name}_b{beta}_k{top_k*2}_rerank_t{top_k}_filter_reflection_nocot_compact_eval.txt',
        (True, False, True): f'CSBJ_KMUH_LungCancer_node_examined_positive_{model_name}_b{beta}_k{top_k}_filter_keywords_reflection_nocot_compact_eval.txt',
        (False, False, True): f'CSBJ_KMUH_LungCancer_node_examined_positive_{model_name}_b{beta}_k{top_k}_filter_reflection_nocot_compact_eval.txt',
        (True, True, False): f'CSBJ_KMUH_LungCancer_node_examined_positive_{model_name}_b{beta}_k{top_k*2}_rerank_t{top_k}_filter_keywords_nocot_compact_eval.txt',
        (False, True, False): f'CSBJ_KMUH_LungCancer_node_examined_positive_{model_name}_b{beta}_k{top_k*2}_rerank_t{top_k}_filter_nocot_compact_eval.txt',
        (True, False, False): f'CSBJ_KMUH_LungCancer_node_examined_positive_{model_name}_b{beta}_k{top_k}_filter_keywords_nocot_compact_eval.txt',
        (False, False, False ): f'CSBJ_KMUH_LungCancer_node_examined_positive_{model_name}_b{beta}_k{top_k}_filter_nocot_compact_eval.txt'
        }
        write_path = conditions.get((keywords_filter, reranker, reflection))
        with open(write_path, 'w', encoding='utf-8') as w:
            w.write('Node examined\n')
            w.write(f'\tPrecision: {round(nodes_examined_precision, 4)}\n')
            w.write(f'\tRecall: {round(nodes_examined_recall, 4)}\n')
            w.write(f'\tF-score: {round(nodes_examined_fscore, 4)}\n')
            
            w.write('\nNode positive\n')
            w.write(f'\tPrecision: {round(nodes_positive_precision, 4)}\n')
            w.write(f'\tRecall: {round(nodes_positive_recall, 4)}\n')
            w.write(f'\tF-score: {round(nodes_positive_fscore, 4)}\n')
        
        print('Node examined\n')
        print(f'Precision: {round(nodes_examined_precision, 4)}')
        print(f'Recall: {round(nodes_examined_recall, 4)}')
        print(f'F-score: {round(nodes_examined_fscore, 4)}')
        
        print('\nNode positive\n')
        print(f'Precision: {round(nodes_positive_precision, 4)}')
        print(f'Recall: {round(nodes_positive_recall, 4)}')
        print(f'F-score: {round(nodes_positive_fscore, 4)}')
    # [Cell 47] 輸出與評估：NE/NP
    # - 輸出每病人結果至 .jsonl
    # - 分別計算 examined 與 positive 的 Precision/Recall/F1
    # - 另存 *eval.txt（帶設定參數於檔名）


    # In[ ]:


    def ReflectionWorkflow(query_engine, query, wrong_output, max_retries=3):
        previous_output = wrong_output
        for i in range(max_retries):
            reflection_prompt = """
            Your task is to accurately extract {registry_item_1} and {registry_item_2} information for {cancer_type} from the provided input. The response must be unique, precise, and free of ambiguities, ensuring there are no multiple options or unclear elements.
            The output must be a single, valid JSON object with no additional text, explanations, or alternative options. If the required {registry_item_1} and {registry_item_2} information is not available in the input, return a JSON object explicitly indicating their unavailability. Additionally, suggest consulting another report that may contain the necessary registry items.
            Previously, an incorrect response was generated as follows:
            {wrong_answer}
            Ensure the corrected response strictly adheres to the required format, avoiding any extraneous text, explanations, or repeated schema elements.
            """
            # print(f'retry {i+1}')
            reflection_prompt = reflection_prompt.format(
                wrong_answer=previous_output,
                registry_item_1 = registry_item_1,
                registry_item_2 = registry_item_2,
                cancer_type = cancer_type,
            )
            prompt = query
            prompt += reflection_prompt
            # print(f'before reflection: {reflection_prompt}\n')
            response = query_engine.query(prompt)
            json_pattern = r'{([^}]*)}'
            generated_text = str(response)
            previous_output = generated_text
            # print(f'after reflection: {generated_text}\n')
            try:
                all_json_text = re.findall(json_pattern, generated_text)
                if len(all_json_text) > 1:
                    continue
                json_text = f'{{{all_json_text[-1]}}}'
                response_json = json.loads(json_text)
                flag = False
                for code in response_json.values():
                    if code == 'NA':
                        flag = True
                        break
                if flag == False:
                    break
            except:
                pass
        return generated_text
    # - 若 NA 或不合規 → 觸發反思提示，限制單一 JSON，最多 3 次。


    # In[ ]:


    '''
    CSBJ KMUH
    Lung Cancer
    '''
    import json
    from tqdm.notebook import tqdm
    from llama_index.core import VectorStoreIndex
    #from llama_index.postprocessor.flag_embedding_reranker import FlagEmbeddingReranker
    from llama_index.postprocessor.flag_embedding_reranker.base import FlagEmbeddingReranker

    from llama_index.core.postprocessor import KeywordNodePostprocessor
    from llama_index.core.vector_stores import (
        MetadataFilters,
        ExactMatchFilter,
    )

    '''
    rerank (sim_rerank = 10_5; 20_10; 30_15)
    '''
    top_k_list = [5] # number of source nodes
    model_name = selected_model.split('/')[-1].strip()
    surgical_keywords = ['Destruction', 'Excision', 'Laser ablation', 'Cryosurgery', 'Electrocautery', 'Fulguration', 'Hot forceps', 'Laser excision', 'Bronchial sleeve resection', 'Wedge resection', 'Segmental resection', 'Lingulectomy', 'Resection of lobe', 'Bilobectomy', 'Partial pneumonectomy', 'Lobectomy', 'Mediastinal lymph node dissection', 'Pneumonectomy', 'Mediastinal lymph node dissection', 'Radical pneumonectomy', 'Lymph node dissection', 'Extended pneumonectomy', 'Extended pneumonectomy plus pleura', 'Extended pneumonectomy plus diaphragm', 'Extended radical pneumonectomy', 'Resection of lung', 'Surgery']
    extend_surgical_keywords = list()
    for term in surgical_keywords:
        extend_surgical_keywords.append(term)
        extend_surgical_keywords.append(term.lower())

    # keywords filter, reranker and reflection
    for item in top_k_list:
        patients_predict = dict()
        reranker = FlagEmbeddingReranker(
            top_n=item,
            model=reranker_model,
        )
        top_k = item*2
        print(f'[Current config]')
        print(f'LLM: {model_name}')
        print(f'Keywords filter: True')
        print(f'Reranker: True')
        print(f'Reflection: True')
        print(f'Retrieve Top-k: {top_k}')
        print(f'Rerank Top-k: {item}')
        for id, docs in tqdm(patients.items()):
            patients_predict[id] = dict()        
            index = VectorStoreIndex.from_documents(docs)
            query_engine = index.as_query_engine(
                filters=MetadataFilters(filters=[ExactMatchFilter(key="report_type", value="Path Report")]),
                node_postprocessors=[KeywordNodePostprocessor(required_keywords = extend_surgical_keywords), reranker],
                similarity_top_k=top_k,
                response_mode="compact"
            ) 
            response = query_engine.query(query) 
            if 'DeepSeek-R1' in model_name:
                generated_text = re.sub(r".*?</think>", "", str(response), flags=re.DOTALL)
                think_text = str(response).replace(generated_text, '')
            else:
                generated_text = str(response)
                think_text = 'NA'
            patients_predict = node_examined_positive_post_processing(id, generated_text, patients_predict, item, think_text) # reranker
            if ((patients_predict[id]['NODE_EXAMINED'] == 'NA') or (patients_predict[id]['NODE_POSITIVE'] == 'NA')):
                generated_text = ReflectionWorkflow(query_engine, query, generated_text)
                patients_predict = node_examined_positive_post_processing(id, generated_text, patients_predict, item, think_text) # reranker
                if ((patients_predict[id]['NODE_EXAMINED'] == 'NA') or (patients_predict[id]['NODE_POSITIVE'] == 'NA')):
                    patients_predict[id]['NODE_EXAMINED'] = '00'
                    patients_predict[id]['NODE_POSITIVE'] = '98'
        write_node_examined_positive(model_name, True, True, True, item, patients_predict)   
    # - 建索引→查詢→後處理→必要時反思→輸出與評估


    # # Pathologic TNM
    # #為 pT/pN/pM 的後處理、寫檔、反思、主程式。

    # In[ ]:


    def pathologic_TNM_post_processing (id, generated_text, patients_predict, top_k, think_text):
        if think_text == 'NA':
            if generated_text == 'Empty Response':
                patients_predict[id]['PATH_T'] = 'X'
                patients_predict[id]['PATH_T_ACTUAL'] = ','.join(patients_label[id]['PATH_T'])
                patients_predict[id]['PATH_N'] = 'X'
                patients_predict[id]['PATH_N_ACTUAL'] = ','.join(patients_label[id]['PATH_N'])
                patients_predict[id]['PATH_M'] = 'B'
                patients_predict[id]['PATH_M_ACTUAL'] = ','.join(patients_label[id]['PATH_M'])
                patients_predict[id]['EXPLAIN'] = 'The provided information does not contain sufficient details to determine the PATH_T, PATH_N and PATH_M of the lung cancer.'
                patients_predict[id]['CITE'] = 'The report does not provide any information about the primary tumor size or extent, lymph node metastasis, or distant metastasis specific to lung cancer.'
            else:
                json_pattern = r'{([^}]*)}'
                try:
                    all_json_text = re.findall(json_pattern, generated_text)
                    if len(all_json_text) > 1:
                        patients_predict[id]['PATH_T'] = 'NA'
                        patients_predict[id]['PATH_T_ACTUAL'] = ','.join(patients_label[id]['PATH_T'])
                        patients_predict[id]['PATH_N'] = 'NA'
                        patients_predict[id]['PATH_N_ACTUAL'] = ','.join(patients_label[id]['PATH_N'])
                        patients_predict[id]['PATH_M'] = 'NA'
                        patients_predict[id]['PATH_N_ACTUAL'] = ','.join(patients_label[id]['PATH_M'])
                        patients_predict[id]['EXPLAIN'] = 'NA'
                        patients_predict[id]['CITE'] = 'NA'
                    else:
                        json_text = f'{{{all_json_text[-1]}}}'
                        response_json = json.loads(json_text)
                except:
                        patients_predict[id]['PATH_T'] = 'NA'
                        patients_predict[id]['PATH_T_ACTUAL'] = ','.join(patients_label[id]['PATH_T'])
                        patients_predict[id]['PATH_N'] = 'NA'
                        patients_predict[id]['PATH_N_ACTUAL'] = ','.join(patients_label[id]['PATH_N'])
                        patients_predict[id]['PATH_M'] = 'NA'
                        patients_predict[id]['PATH_N_ACTUAL'] = ','.join(patients_label[id]['PATH_M'])
                        patients_predict[id]['EXPLAIN'] = 'NA'
                        patients_predict[id]['CITE'] = 'NA'
                try:
                    patients_predict[id]['PATH_T'] =  response_json['pathologic T'].strip()
                    patients_predict[id]['PATH_T_ACTUAL'] = ','.join(patients_label[id]['PATH_T'])
                except:
                    patients_predict[id]['PATH_T'] = 'NA'
                    patients_predict[id]['PATH_T_ACTUAL'] = ','.join(patients_label[id]['PATH_T'])
                try: 
                    patients_predict[id]['PATH_N'] = response_json['pathologic N'].strip()
                    patients_predict[id]['PATH_N_ACTUAL'] = ','.join(patients_label[id]['PATH_N'])
                except:
                    patients_predict[id]['PATH_N'] = 'NA'
                    patients_predict[id]['PATH_N_ACTUAL'] = ','.join(patients_label[id]['PATH_N'])
                try: 
                    patients_predict[id]['PATH_M'] = response_json['pathologic M'].strip()
                    patients_predict[id]['PATH_M_ACTUAL'] = ','.join(patients_label[id]['PATH_M'])
                except:
                    patients_predict[id]['PATH_M'] = 'NA'
                    patients_predict[id]['PATH_M_ACTUAL'] = ','.join(patients_label[id]['PATH_M'])
                try:
                    patients_predict[id]['EXPLAIN'] = response_json['explain'].strip()
                except:
                    patients_predict[id]['EXPLAIN'] = 'NA'
                try:
                    patients_predict[id]['CITE'] = response_json['cite'].strip()
                except:
                    patients_predict[id]['CITE'] = 'NA'
        else:
            if generated_text == 'Empty Response':
                        patients_predict[id]['PATH_T'] = 'X'
                        patients_predict[id]['PATH_T_ACTUAL'] = ','.join(patients_label[id]['PATH_T'])
                        patients_predict[id]['PATH_N'] = 'X'
                        patients_predict[id]['PATH_N_ACTUAL'] = ','.join(patients_label[id]['PATH_N'])
                        patients_predict[id]['PATH_M'] = 'B'
                        patients_predict[id]['PATH_M_ACTUAL'] = ','.join(patients_label[id]['PATH_M'])
                        patients_predict[id]['THINK'] = 'NA'
                        patients_predict[id]['EXPLAIN'] = 'The provided information does not contain sufficient details to determine the PATH_T, PATH_N and PATH_M of the lung cancer.'
                        patients_predict[id]['CITE'] = 'The report does not provide any information about the primary tumor size or extent, lymph node metastasis, or distant metastasis specific to lung cancer.'
            else:
                json_pattern = r'{([^}]*)}'
                try:
                    all_json_text = re.findall(json_pattern, generated_text)
                    if len(all_json_text) > 1:
                        patients_predict[id]['PATH_T'] = 'NA'
                        patients_predict[id]['PATH_T_ACTUAL'] = ','.join(patients_label[id]['PATH_T'])
                        patients_predict[id]['PATH_N'] = 'NA'
                        patients_predict[id]['PATH_N_ACTUAL'] = ','.join(patients_label[id]['PATH_N'])
                        patients_predict[id]['PATH_M'] = 'NA'
                        patients_predict[id]['PATH_N_ACTUAL'] = ','.join(patients_label[id]['PATH_M'])
                        patients_predict[id]['THINK'] = 'NA'
                        patients_predict[id]['EXPLAIN'] = 'NA'
                        patients_predict[id]['CITE'] = 'NA'
                    else:
                        json_text = f'{{{all_json_text[-1]}}}'
                        response_json = json.loads(json_text)
                except:
                        patients_predict[id]['PATH_T'] = 'NA'
                        patients_predict[id]['PATH_T_ACTUAL'] = ','.join(patients_label[id]['PATH_T'])
                        patients_predict[id]['PATH_N'] = 'NA'
                        patients_predict[id]['PATH_N_ACTUAL'] = ','.join(patients_label[id]['PATH_N'])
                        patients_predict[id]['PATH_M'] = 'NA'
                        patients_predict[id]['PATH_N_ACTUAL'] = ','.join(patients_label[id]['PATH_M'])
                        patients_predict[id]['THINK'] = 'NA'
                        patients_predict[id]['EXPLAIN'] = 'NA'
                        patients_predict[id]['CITE'] = 'NA'
                try:
                    patients_predict[id]['PATH_T'] =  response_json['pathologic T'].strip()
                    patients_predict[id]['PATH_T_ACTUAL'] = ','.join(patients_label[id]['PATH_T'])
                except:
                    patients_predict[id]['PATH_T'] = 'NA'
                    patients_predict[id]['PATH_T_ACTUAL'] = ','.join(patients_label[id]['PATH_T'])
                try: 
                    patients_predict[id]['PATH_N'] = response_json['pathologic N'].strip()
                    patients_predict[id]['PATH_N_ACTUAL'] = ','.join(patients_label[id]['PATH_N'])
                except:
                    patients_predict[id]['PATH_N'] = 'NA'
                    patients_predict[id]['PATH_N_ACTUAL'] = ','.join(patients_label[id]['PATH_N'])
                try: 
                    patients_predict[id]['PATH_M'] = response_json['pathologic M'].strip()
                    patients_predict[id]['PATH_M_ACTUAL'] = ','.join(patients_label[id]['PATH_M'])
                except:
                    patients_predict[id]['PATH_M'] = 'NA'
                    patients_predict[id]['PATH_M_ACTUAL'] = ','.join(patients_label[id]['PATH_M'])
                try:
                    patients_predict[id]['THINK'] = think_text
                except:
                    patients_predict[id]['THINK'] = 'NA'
                try:
                    patients_predict[id]['EXPLAIN'] = response_json['explain'].strip()
                except:
                    patients_predict[id]['EXPLAIN'] = 'NA'
                try:
                    patients_predict[id]['CITE'] = response_json['cite'].strip()
                except:
                    patients_predict[id]['CITE'] = 'NA'
        for i in range (top_k):
            node = 'SOURCE_NODES_' + str(i+1)
            try:
                patients_predict[id][node] = dict()
                patients_predict[id][node]['metadata'] = response.source_nodes[i].metadata
                patients_predict[id][node]['score'] = response.source_nodes[i].score
                patients_predict[id][node]['text'] = response.source_nodes[i].text
            except:
                patients_predict[id][node] = dict()
                patients_predict[id][node]['metadata'] = 'NA'
                patients_predict[id][node]['score'] = 'NA'
                patients_predict[id][node]['text'] = 'NA'
        # pathologic TNM
        if 'T' in patients_predict[id]['PATH_T']:
            patients_predict[id]['PATH_T'] = patients_predict[id]['PATH_T'].replace('T', '').strip().upper()
        else:
            patients_predict[id]['PATH_T'] = patients_predict[id]['PATH_T'].upper()
        if 'N' in patients_predict[id]['PATH_N']:
            patients_predict[id]['PATH_N'] = patients_predict[id]['PATH_N'].replace('N', '').strip().upper()
        else:
            patients_predict[id]['PATH_N'] = patients_predict[id]['PATH_N'].upper()
        if 'M' in patients_predict[id]['PATH_M']:
            patients_predict[id]['PATH_M'] = patients_predict[id]['PATH_M'].replace('M', '').strip().upper()  
        else:
            patients_predict[id]['PATH_M'] = patients_predict[id]['PATH_M'].upper()
        if len(patients_predict[id]['PATH_M']) == 1:
            patients_predict[id]['PATH_M'] = patients_predict[id]['PATH_M'].replace('X', 'B').strip()
            patients_predict[id]['PATH_M'] = patients_predict[id]['PATH_M'].replace('0', 'B').strip() 
        return patients_predict
    # [Cell 51] 後處理：pTNM
    # - 解析 JSON，取 pathologic T/N/M + explain/cite/think
    # - 正規化：
    #   * 去除代碼前綴字母（保持純 T/N/M 階層）
    #   * PATH_M 若為單字元 → 一律轉為 'B'（將 X/0 視作 B）
    # - Empty Response 特別給定 T='X', N='X', M='B'
    # - 保存檢索來源 SOURCE_NODES_i


    # In[ ]:


    def write_pathologic_TNM(model_name, keywords_filter, reranker, reflection, top_k, patients_predict, beta=1):
        conditions = {
        (True, True, True): f'CSBJ_KMUH_LungCancer_pathologic_TNM_{model_name}_k{top_k*2}_rerank_t{top_k}_filter_keywords_reflection_nocot_compact.jsonl',
        (False, True, True): f'CSBJ_KMUH_LungCancer_pathologic_TNM_{model_name}_k{top_k*2}_rerank_t{top_k}_filter_reflection_nocot_compact.jsonl',
        (True, False, True): f'CSBJ_KMUH_LungCancer_pathologic_TNM_{model_name}_k{top_k}_filter_keywords_reflection_nocot_compact.jsonl',
        (False, False, True): f'CSBJ_KMUH_LungCancer_pathologic_TNM_{model_name}_k{top_k}_filter_reflection_nocot_compact.jsonl',
        (True, True, False): f'CSBJ_KMUH_LungCancer_pathologic_TNM_{model_name}_k{top_k*2}_rerank_t{top_k}_filter_keywords_nocot_compact.jsonl',
        (False, True, False): f'CSBJ_KMUH_LungCancer_pathologic_TNM_{model_name}_k{top_k*2}_rerank_t{top_k}_filter_nocot_compact.jsonl',
        (True, False, False): f'CSBJ_KMUH_LungCancer_pathologic_TNM_{model_name}_k{top_k}_filter_keywords_nocot_compact.jsonl',
        (False, False, False ): f'CSBJ_KMUH_LungCancer_pathologic_TNM_{model_name}_k{top_k}_filter_nocot_compact.jsonl'
        }
        write_path = conditions.get((keywords_filter, reranker, reflection))
        with jsonlines.open(write_path, mode='w') as w:
            for k,v in patients_predict.items():
                w.write(dict([(k, v)]))

        pathologic_T_tp, pathologic_T_fp, pathologic_T_fn = 0, 0, 0
        pathologic_N_tp, pathologic_N_fp, pathologic_N_fn = 0, 0, 0
        pathologic_M_tp, pathologic_M_fp, pathologic_M_fn = 0, 0, 0
        
        for k,v in patients_label.items():
            pathologic_T_predict = patients_predict[k]['PATH_T'].split(',')
            pathologic_T_actual = v['PATH_T']
            pathologic_T_predict = [item.upper() for item in pathologic_T_predict]
            pathologic_T_actual = [item.upper() for item in pathologic_T_actual]
            
            count_pathologic_T_in_actual = len(set(pathologic_T_predict) & set(pathologic_T_actual))
            count_pathologic_T_in_NA = len(set(pathologic_T_predict) & set(['NA', 'N/A']))
            count_pathologic_T_not_in_actual = len(pathologic_T_predict) - count_pathologic_T_in_actual - count_pathologic_T_in_NA
        
            if  count_pathologic_T_in_actual > 0:
                pathologic_T_tp += count_pathologic_T_in_actual
            if  count_pathologic_T_in_NA > 0 :
                pathologic_T_fn += count_pathologic_T_in_NA
            if  count_pathologic_T_not_in_actual > 0:
                pathologic_T_fp += count_pathologic_T_not_in_actual
        
        for k,v in patients_label.items():
            pathologic_N_predict = patients_predict[k]['PATH_N'].split(',')
            pathologic_N_actual = v['PATH_N']
        
            count_pathologic_N_in_actual = len(set(pathologic_N_predict) & set(pathologic_N_actual))
            count_pathologic_N_in_NA = len(set(pathologic_N_predict) & set(['NA', 'N/A']))
            count_pathologic_N_not_in_actual = len(pathologic_N_predict) - count_pathologic_N_in_actual - count_pathologic_N_in_NA
        
            if count_pathologic_N_in_actual > 0:
                pathologic_N_tp += count_pathologic_N_in_actual
            if count_pathologic_N_in_NA > 0:
                pathologic_N_fn += count_pathologic_N_in_NA
            if count_pathologic_N_not_in_actual > 0:
                pathologic_N_fp += count_pathologic_N_not_in_actual
        
        for k,v in patients_label.items():
            pathologic_M_predict = patients_predict[k]['PATH_M'].split(',')
            pathologic_M_actual = v['PATH_M']
        
            count_pathologic_M_in_actual = len(set(pathologic_M_predict) & set(pathologic_M_actual))
            count_pathologic_M_in_NA = len(set(pathologic_M_predict) & set(['NA', 'N/A']))
            count_pathologic_M_not_in_actual = len(pathologic_M_predict) - count_pathologic_M_in_actual - count_pathologic_M_in_NA
        
            if count_pathologic_M_in_actual > 0:
                pathologic_M_tp += count_pathologic_M_in_actual
            if count_pathologic_M_in_NA > 0:
                pathologic_M_fn += count_pathologic_M_in_NA
            if count_pathologic_M_not_in_actual > 0:
                pathologic_M_fp += count_pathologic_M_not_in_actual

        if pathologic_T_tp == 0:
            pathologic_T_precision = 0
            pathologic_T_recall = 0
            pathologic_T_fscore = 0
        else:
            pathologic_T_precision = pathologic_T_tp/(pathologic_T_tp+pathologic_T_fp)
            pathologic_T_recall = pathologic_T_tp/(pathologic_T_tp+pathologic_T_fn)
            pathologic_T_fscore = (1+beta**2)*pathologic_T_precision*pathologic_T_recall/((beta**2)*pathologic_T_precision+pathologic_T_recall)

        if pathologic_N_tp == 0:
            pathologic_N_precision = 0
            pathologic_N_recall = 0
            pathologic_N_fscore = 0
        else:
            pathologic_N_precision = pathologic_N_tp/(pathologic_N_tp+pathologic_N_fp)
            pathologic_N_recall = pathologic_N_tp/(pathologic_N_tp+pathologic_N_fn)
            pathologic_N_fscore = (1+beta**2)*pathologic_N_precision*pathologic_N_recall/((beta**2)*pathologic_N_precision+pathologic_N_recall)

        if pathologic_M_tp == 0:
            pathologic_M_precision = 0
            pathologic_M_recall = 0
            pathologic_M_fscore = 0
        else:
            pathologic_M_precision = pathologic_M_tp/(pathologic_M_tp+pathologic_M_fp)
            pathologic_M_recall = pathologic_M_tp/(pathologic_M_tp+pathologic_M_fn)
            pathologic_M_fscore = (1+beta**2)*pathologic_M_precision*pathologic_M_recall/((beta**2)*pathologic_M_precision+pathologic_M_recall)

        conditions = {
        (True, True, True): f'CSBJ_KMUH_LungCancer_pathologic_TNM_{model_name}_b{beta}_k{top_k*2}_rerank_t{top_k}_filter_keywords_reflection_nocot_compact_eval.txt',
        (False, True, True): f'CSBJ_KMUH_LungCancer_pathologic_TNM_{model_name}_b{beta}_k{top_k*2}_rerank_t{top_k}_filter_reflection_nocot_compact_eval.txt',
        (True, False, True): f'CSBJ_KMUH_LungCancer_pathologic_TNM_{model_name}_b{beta}_k{top_k}_filter_keywords_reflection_nocot_compact_eval.txt',
        (False, False, True): f'CSBJ_KMUH_LungCancer_pathologic_TNM_{model_name}_b{beta}_k{top_k}_filter_reflection_nocot_compact_eval.txt',
        (True, True, False): f'CSBJ_KMUH_LungCancer_pathologic_TNM_{model_name}_b{beta}_k{top_k*2}_rerank_t{top_k}_filter_keywords_nocot_compact_eval.txt',
        (False, True, False): f'CSBJ_KMUH_LungCancer_pathologic_TNM_{model_name}_b{beta}_k{top_k*2}_rerank_t{top_k}_filter_nocot_compact_eval.txt',
        (True, False, False): f'CSBJ_KMUH_LungCancer_pathologic_TNM_{model_name}_b{beta}_k{top_k}_filter_keywords_nocot_compact_eval.txt',
        (False, False, False ): f'CSBJ_KMUH_LungCancer_pathologic_TNM_{model_name}_b{beta}_k{top_k}_filter_nocot_compact_eval.txt'
        }
        write_path = conditions.get((keywords_filter, reranker, reflection))
        with open(write_path, 'w', encoding='utf-8') as w:
            w.write('Pathologic T\n')
            w.write(f'\tPrecision: {round(pathologic_T_precision, 4)}\n')
            w.write(f'\tRecall: {round(pathologic_T_recall, 4)}\n')
            w.write(f'\tF-score: {round(pathologic_T_fscore, 4)}\n')
            
            w.write('\nPathologic N\n')
            w.write(f'\tPrecision: {round(pathologic_N_precision, 4)}\n')
            w.write(f'\tRecall: {round(pathologic_N_recall, 4)}\n')
            w.write(f'\tF-score: {round(pathologic_N_fscore, 4)}\n')
        
            w.write('\nPathologic M\n')
            w.write(f'\tPrecision: {round(pathologic_M_precision, 4)}\n')
            w.write(f'\tRecall: {round(pathologic_M_recall, 4)}\n')
            w.write(f'\tF-score: {round(pathologic_M_fscore, 4)}\n')
        
        print('Pathologic T\n')
        print(f'Precision: {round(pathologic_T_precision, 4)}')
        print(f'Recall: {round(pathologic_T_recall, 4)}')
        print(f'F-score: {round(pathologic_T_fscore, 4)}')
        
        print('\nPathologic N\n')
        print(f'Precision: {round(pathologic_N_precision, 4)}')
        print(f'Recall: {round(pathologic_N_recall, 4)}')
        print(f'F-score: {round(pathologic_N_fscore, 4)}')
        
        print('\nPathologic M\n')
        print(f'Precision: {round(pathologic_M_precision, 4)}')
        print(f'Recall: {round(pathologic_M_recall, 4)}')
        print(f'F-score: {round(pathologic_M_fscore, 4)}')
    # [Cell 52] 輸出與評估：pTNM
    # - 逐病人輸出 pT/pN/pM 預測
    # - 分別計算 T/N/M 的 Precision/Recall/F1
    # - 輸出 *eval.txt（附帶 reranker/reflection/top_k 等設定）


    # In[ ]:


    def ReflectionWorkflow(query_engine, query, wrong_output, max_retries=3):
        previous_output = wrong_output
        for i in range(max_retries):
            reflection_prompt = """
            Your task is to accurately extract {registry_item_1}, {registry_item_2} and {registry_item_3} information for {cancer_type} from the provided input. The response must be unique, precise, and free of ambiguities, ensuring there are no multiple options or unclear elements.
            The output must be a single, valid JSON object with no additional text, explanations, or alternative options. If the required {registry_item_1}, {registry_item_2} and {registry_item_3} information is not available in the input, return a JSON object explicitly indicating their unavailability. Additionally, suggest consulting another report that may contain the necessary registry items.
            Previously, an incorrect response was generated as follows:
            {wrong_answer}
            Ensure the corrected response strictly adheres to the required format, avoiding any extraneous text, explanations, or repeated schema elements.
            """
            # print(f'retry {i+1}')
            reflection_prompt = reflection_prompt.format(
                wrong_answer=previous_output,
                registry_item_1 = registry_item_1,
                registry_item_2 = registry_item_2,
                registry_item_3 = registry_item_3,
                cancer_type = cancer_type,
            )
            prompt = query
            prompt += reflection_prompt
            # print(f'before reflection: {reflection_prompt}\n')
            response = query_engine.query(prompt)
            json_pattern = r'{([^}]*)}'
            generated_text = str(response)
            previous_output = generated_text
            # print(f'after reflection: {generated_text}\n')
            try:
                all_json_text = re.findall(json_pattern, generated_text)
                if len(all_json_text) > 1:
                    continue
                json_text = f'{{{all_json_text[-1]}}}'
                response_json = json.loads(json_text)
                flag = False
                for code in response_json.values():
                    if code == 'NA':
                        flag = True
                        break
                if flag == False:
                    break
            except:
                pass
        return generated_text
    # [Cell 53] 反思機制：pTNM
    # - 若 NA/不合規 → 觸發反思，限制單一 JSON，最多 3 次。


    # In[ ]:


    '''
    CSBJ KMUH
    Lung Cancer
    '''
    import json
    from tqdm.notebook import tqdm
    from llama_index.core import VectorStoreIndex
    #from llama_index.postprocessor.flag_embedding_reranker import FlagEmbeddingReranker
    from llama_index.postprocessor.flag_embedding_reranker.base import FlagEmbeddingReranker

    from llama_index.core.postprocessor import KeywordNodePostprocessor
    from llama_index.core.vector_stores import (
        MetadataFilters,
        ExactMatchFilter,
    )

    '''
    rerank (sim_rerank = 10_5; 20_10; 30_15)
    '''
    top_k_list = [5] # number of source nodes
    model_name = selected_model.split('/')[-1].strip()
    surgical_keywords = ['Destruction', 'Excision', 'Laser ablation', 'Cryosurgery', 'Electrocautery', 'Fulguration', 'Hot forceps', 'Laser excision', 'Bronchial sleeve resection', 'Wedge resection', 'Segmental resection', 'Lingulectomy', 'Resection of lobe', 'Bilobectomy', 'Partial pneumonectomy', 'Lobectomy', 'Mediastinal lymph node dissection', 'Pneumonectomy', 'Mediastinal lymph node dissection', 'Radical pneumonectomy', 'Lymph node dissection', 'Extended pneumonectomy', 'Extended pneumonectomy plus pleura', 'Extended pneumonectomy plus diaphragm', 'Extended radical pneumonectomy', 'Resection of lung', 'Surgery']
    extend_surgical_keywords = list()
    for term in surgical_keywords:
        extend_surgical_keywords.append(term)
        extend_surgical_keywords.append(term.lower())

    # keywords filter and reflection
    for item in top_k_list:
        patients_predict = dict()
        top_k = item
        print(f'[Current config]')
        print(f'LLM: {model_name}')
        print(f'Keywords filter: True')
        print(f'Reranker: False')
        print(f'Reflection: True')
        print(f'Retrieve Top-k: {top_k}\n')
        for id, docs in tqdm(patients.items()):
            patients_predict[id] = dict()        
            index = VectorStoreIndex.from_documents(docs)
            query_engine = index.as_query_engine(
                filters=MetadataFilters(filters=[ExactMatchFilter(key="report_type", value="Path Report")]),
                node_postprocessors=[KeywordNodePostprocessor(required_keywords = extend_surgical_keywords)],
                similarity_top_k=top_k,
                response_mode="compact"
            )    
            response = query_engine.query(query)   
            if 'DeepSeek-R1' in model_name:
                generated_text = re.sub(r".*?</think>", "", str(response), flags=re.DOTALL)
                think_text = str(response).replace(generated_text, '')
            else:
                generated_text = str(response)
                think_text = 'NA'
            patients_predict = pathologic_TNM_post_processing(id, generated_text, patients_predict, item, think_text) # querying    
            if ((patients_predict[id]['PATH_T'] == 'NA') or (patients_predict[id]['PATH_N'] == 'NA') or (patients_predict[id]['PATH_M'] == 'NA')):
                generated_text = ReflectionWorkflow(query_engine, query, generated_text)
                patients_predict = pathologic_TNM_post_processing(id, generated_text, patients_predict, item, think_text) # querying
                if (patients_predict[id]['PATH_T'] == 'NA') and (patients_predict[id]['PATH_N'] == 'NA') and (patients_predict[id]['PATH_M'] == 'NA'):
                    patients_predict[id]['PATH_T'] = 'X'
                    patients_predict[id]['PATH_N'] = 'X'
                    patients_predict[id]['PATH_M'] = 'B'
        write_pathologic_TNM(model_name, True, False, True, item, patients_predict)
    # [Cell 54] 主流程：pTNM
    # - 建索引與查詢 → 後處理 → 若 NA 觸發反思 → 寫出預測與評估


    # # Tumor Size

    # In[ ]:


    def tumor_size_post_processing (id, generated_text, patients_predict, top_k, think_text):
        if think_text == 'NA':
            json_pattern = r'{([^}]*)}'
            try:
                all_json_text = re.findall(json_pattern, generated_text)
                print(all_json_text)
                if len(all_json_text) > 1:
                    patients_predict[id]['TSIZE'] = 'NA'
                    patients_predict[id]['TSIZE_ACTUAL'] = ','.join(patients_label[id]['TSIZE'])
                    patients_predict[id]['EXPLAIN'] = 'NA'
                    patients_predict[id]['CITE'] = 'NA'
                else:
                    json_text = f'{{{all_json_text[-1]}}}'
                    response_json = json.loads(json_text)
            except:
                patients_predict[id]['TSIZE'] = 'NA'
                patients_predict[id]['TSIZE_ACTUAL'] = ','.join(patients_label[id]['TSIZE'])
                patients_predict[id]['EXPLAIN'] = 'NA'
                patients_predict[id]['CITE'] = 'NA'      
            try:
                patients_predict[id]['TSIZE'] =  response_json['tumor size'].strip()
                patients_predict[id]['TSIZE_ACTUAL'] = ','.join(patients_label[id]['TSIZE'])
            except:
                patients_predict[id]['TSIZE'] = 'NA'
                patients_predict[id]['TSIZE_ACTUAL'] = ','.join(patients_label[id]['TSIZE'])
            try:
                patients_predict[id]['EXPLAIN'] = response_json['explain'].strip()
            except:
                patients_predict[id]['EXPLAIN'] = 'NA'
            try:
                patients_predict[id]['CITE'] = response_json['cite'].strip()
            except:
                patients_predict[id]['CITE'] = 'NA'
        else:
            json_pattern = r'{([^}]*)}'
            try:
                all_json_text = re.findall(json_pattern, generated_text)
                if len(all_json_text) > 1:
                    patients_predict[id]['TSIZE'] = 'NA'
                    patients_predict[id]['TSIZE_ACTUAL'] = ','.join(patients_label[id]['TSIZE'])
                    patients_predict[id]['THINK'] = 'NA'
                    patients_predict[id]['EXPLAIN'] = 'NA'
                    patients_predict[id]['CITE'] = 'NA'
                else:
                    json_text = f'{{{all_json_text[-1]}}}'
                    response_json = json.loads(json_text)
            except:
                patients_predict[id]['TSIZE'] = 'NA'
                patients_predict[id]['TSIZE_ACTUAL'] = ','.join(patients_label[id]['TSIZE'])
                patients_predict[id]['THINK'] = 'NA'
                patients_predict[id]['EXPLAIN'] = 'NA'
                patients_predict[id]['CITE'] = 'NA'      
            try:
                patients_predict[id]['TSIZE'] =  response_json['tumor size'].strip()
                patients_predict[id]['TSIZE_ACTUAL'] = ','.join(patients_label[id]['TSIZE'])
            except:
                patients_predict[id]['TSIZE'] = 'NA'
                patients_predict[id]['TSIZE_ACTUAL'] = ','.join(patients_label[id]['TSIZE'])
            try:
                patients_predict[id]['THINK'] = think_text
            except:
                patients_predict[id]['THINK'] = 'NA'
            try:
                patients_predict[id]['EXPLAIN'] = response_json['explain'].strip()
            except:
                patients_predict[id]['EXPLAIN'] = 'NA'
            try:
                patients_predict[id]['CITE'] = response_json['cite'].strip()
            except:
                patients_predict[id]['CITE'] = 'NA'
        for i in range (top_k):
            node = 'SOURCE_NODES_' + str(i+1)
            try:
                patients_predict[id][node] = dict()
                patients_predict[id][node]['metadata'] = response.source_nodes[i].metadata
                patients_predict[id][node]['score'] = response.source_nodes[i].score
                patients_predict[id][node]['text'] = response.source_nodes[i].text
            except:
                patients_predict[id][node] = dict()
                patients_predict[id][node]['metadata'] = 'NA'
                patients_predict[id][node]['score'] = 'NA'
                patients_predict[id][node]['text'] = 'NA'

        # Post-processing tumor size code
        if patients_predict[id]['TSIZE'] != 'NA':
            Tsize = patients_predict[id]['TSIZE']
            try:
                if 'cm' in Tsize:
                    Tsize = Tsize.replace('cm', '').strip()
                    if 'x' in Tsize:
                        Tsize = max(map(float, [size.strip() for size in Tsize.split('x')]))
                    Tsize = float(Tsize)*10
                else:
                    Tsize = Tsize.replace('mm', '').strip()
                    if 'x' in Tsize:
                        Tsize = max(map(float, [size.strip() for size in Tsize.split('x')]))
                    Tsize = float(Tsize)
            except:
                Tsize = patients_predict[id]['TSIZE']
                sizes = re.findall(r'\d+\.?\d*\s*(?:cm|mm)', Tsize)
                if len(sizes) != 0:
                    max_size = 0
                    for size in sizes:
                        if 'cm' in size:
                            size_in_mm = float(size.replace('cm', '').strip())*10
                            if size_in_mm > max_size:
                                max_size = size_in_mm
                        else:
                            size_in_mm = float(size.replace('mm', '').strip())
                            if size_in_mm > max_size:
                                max_size = size_in_mm
                    Tsize = max_size
                    print(f'Tsize: {Tsize}')
                else:
                    Tsize = 'NA'
            if Tsize != 'NA':
                if Tsize <= 1:
                    Tsize = '001'
                else:
                    Tsize = round(Tsize)
                    if Tsize >= 989:
                        Tsize = '989'
                    else:
                        if len(str(Tsize)) == 3:
                            Tsize = str(Tsize)
                        elif len(str(Tsize)) == 2:
                            Tsize = '0' + str(Tsize)
                        else:
                            Tsize = '00' + str(Tsize)
            patients_predict[id]['TSIZE'] = Tsize
        return patients_predict
    # [Cell 56] 後處理：TSIZE
    # - 支援 cm/mm 與 a×b 格式：取最大徑、統一轉 mm
    # - 轉三位數碼：≤1→001、≥989→989、其他四捨五入補零（如 4→004, 12→012）
    # - 若 JSON 取不到：正則掃描原文尺寸→取最大值→轉碼
    # - 保留 SOURCE_NODES_i 溯源


    # In[ ]:


    def write_tumor_size(model_name, reranker, reflection, top_k, patients_predict, beta=1):
        if (reranker==True and reflection==True):
            write_path = f'CSBJ_KMUH_LungCancer_tumor_size_{model_name}_k{top_k*2}_rerank_t{top_k}_reflection_nocot_compact.jsonl'
        elif (reranker==False and reflection==True):
            write_path = f'CSBJ_KMUH_LungCancer_tumor_size_{model_name}_k{top_k}_reflection_nocot_compact.jsonl'
        elif (reranker==True and reflection==False):
            write_path = f'CSBJ_KMUH_LungCancer_tumor_size_{model_name}_k{top_k*2}_rerank_t{top_k}_nocot_compact.jsonl'
        else:
            write_path = f'CSBJ_KMUH_LungCancer_tumor_size_{model_name}_k{top_k}_nocot_compact.jsonl'
        with jsonlines.open(write_path, mode='w') as w:
            for k,v in patients_predict.items():
                w.write(dict([(k, v)]))

        tumor_size_tp, tumor_size_fp, tumor_size_fn = 0, 0, 0
        
        for k,v in patients_label.items():
            tumor_size_predict = patients_predict[k]['TSIZE'].split(',')
            tumor_size_actual = v['TSIZE']
            tumor_size_predict = [item.upper() for item in tumor_size_predict]
            tumor_size_actual = [item.upper() for item in tumor_size_actual]
            
            count_tumor_size_in_actual = len(set(tumor_size_predict) & set(tumor_size_actual))
            count_tumor_size_in_NA = len(set(tumor_size_predict) & set(['NA', 'N/A']))
            count_tumor_size_not_in_actual = len(tumor_size_predict) - count_tumor_size_in_actual - count_tumor_size_in_NA
        
            if  count_tumor_size_in_actual > 0:
                tumor_size_tp += count_tumor_size_in_actual
            if  count_tumor_size_in_NA > 0 :
                tumor_size_fn += count_tumor_size_in_NA
            if  count_tumor_size_not_in_actual > 0:
                tumor_size_fp += count_tumor_size_not_in_actual

        if tumor_size_tp == 0:
            tumor_size_precision = 0
            tumor_size_recall = 0
            tumor_size_fscore = 0
        else:
            tumor_size_precision = tumor_size_tp/(tumor_size_tp+tumor_size_fp)
            tumor_size_recall = tumor_size_tp/(tumor_size_tp+tumor_size_fn)
            tumor_size_fscore = (1+beta**2)*tumor_size_precision*tumor_size_recall/((beta**2)*tumor_size_precision+tumor_size_recall)

        if (reranker==True and reflection==True):
            write_path = write_path = f'CSBJ_KMUH_LungCancer_tumor_size_{model_name}_b{beta}_k{top_k*2}_rerank_t{top_k}_reflection_nocot_compact_eval.txt'
        elif (reranker==False and reflection==True):
            write_path = f'CSBJ_KMUH_LungCancer_tumor_size_{model_name}_b{beta}_k{top_k}_reflection_nocot_compact_eval.txt'
        elif (reranker==True and reflection==False):
            write_path = f'CSBJ_KMUH_LungCancer_tumor_size_{model_name}_b{beta}_k{top_k*2}_rerank_t{top_k}_nocot_compact_eval.txt'
        else:
            write_path = f'CSBJ_KMUH_LungCancer_tumor_size_{model_name}_b{beta}_k{top_k}_nocot_compact_eval.txt'
    
        with open(write_path, 'w', encoding='utf-8') as w:
            w.write('Tumor size\n')
            w.write(f'\tPrecision: {round(tumor_size_precision, 4)}\n')
            w.write(f'\tRecall: {round(tumor_size_recall, 4)}\n')
            w.write(f'\tF-score: {round(tumor_size_fscore, 4)}\n')
        
        print('Tumor size\n')
        print(f'Precision: {round(tumor_size_precision, 4)}')
        print(f'Recall: {round(tumor_size_recall, 4)}')
        print(f'F-score: {round(tumor_size_fscore, 4)}')
    # [Cell 57] 輸出與評估：TSIZE
    # - 寫出每病人 TSIZE 預測
    # - 計算 Precision/Recall/F1 並輸出 *eval.txt


    # In[ ]:


    def ReflectionWorkflow(query_engine, query, wrong_output, max_retries=3):
        previous_output = wrong_output
        for i in range(max_retries):
            reflection_prompt = """
            Your task is to extract the most accurate {registry_item} information for {cancer_type} based on the provided input. The response must be unique and unambiguous, without multiple options or ambiguities.
            The output must be formatted as a single, valid JSON object, avoiding any additional text, explanations, or multiple options.
            If the required {registry_item} information is not provided, return a JSON object indicating its unavailability and suggest locating another report that contains the necessary registry item.
            Previously, an incorrect response was generated as follows:
            {wrong_answer}
            Ensure the corrected response strictly adheres to the required format and contains no extraneous text or schema repetition.
            """
            # print(f'retry {i+1}')
            reflection_prompt = reflection_prompt.format(
                wrong_answer=previous_output,
                registry_item = registry_item,
                cancer_type = cancer_type,
            )
            prompt = query
            prompt += reflection_prompt
            # print(f'before reflection: {reflection_prompt}\n')
            response = query_engine.query(prompt)
            json_pattern = r'{([^}]*)}'
            generated_text = str(response)
            previous_output = generated_text
            # print(f'after reflection: {generated_text}\n')
            try:
                all_json_text = re.findall(json_pattern, generated_text)
                if len(all_json_text) > 1:
                    continue
                json_text = f'{{{all_json_text[-1]}}}'
                response_json = json.loads(json_text)
                flag = False
                for code in response_json.values():
                    if code == 'NA':
                        flag = True
                        break
                if flag == False:
                    break
            except:
                pass
        return generated_text
    # [Cell 58] 反思機制：TSIZE
    # - 若 NA/不合理 → 反思重試（單一 JSON，最多 3 次）


    # In[ ]:


    '''
    CSBJ KMUH
    Lung Cancer
    '''
    import json
    from tqdm.notebook import tqdm
    from llama_index.core import VectorStoreIndex
    #from llama_index.postprocessor.flag_embedding_reranker import FlagEmbeddingReranker
    from llama_index.postprocessor.flag_embedding_reranker.base import FlagEmbeddingReranker

    '''
    rerank (sim_rerank = 10_5; 20_10; 30_15)
    '''
    top_k_list = [15] # number of source nodes
    model_name = selected_model.split('/')[-1].strip()

    # reflection
    for item in top_k_list:
        patients_predict = dict()
        top_k = item
        print(f'[Current config]')
        print(f'LLM: {model_name}')
        print(f'Reranker: False')
        print(f'Reflection: True')
        print(f'Retrieve Top-k: {top_k}\n')
        for id, docs in tqdm(patients.items()):
            patients_predict[id] = dict()        
            index = VectorStoreIndex.from_documents(docs)
            query_engine = index.as_query_engine(similarity_top_k=top_k, response_mode="compact")  # querying        
            response = query_engine.query(query)
            if 'DeepSeek-R1' in model_name:
                generated_text = re.sub(r".*?</think>", "", str(response), flags=re.DOTALL)
                think_text = str(response).replace(generated_text, '')
            else:
                generated_text = str(response)
                think_text = 'NA'
            patients_predict = tumor_size_post_processing(id, generated_text, patients_predict, item, think_text) # querying    
            if patients_predict[id]['TSIZE'] == 'NA':
                generated_text = ReflectionWorkflow(query_engine, query, generated_text)
                patients_predict = tumor_size_post_processing(id, generated_text, patients_predict, item, think_text) # querying
        write_tumor_size(model_name, False, True, item, patients_predict)
    # [Cell 59] 主流程：TSIZE
    # - 索引與檢索 → 後處理 → 必要時反思 → 輸出與評估


    # # Histology
    # #病理形態碼（ICD-O-3 形態碼）

    # In[ ]:


    def histology_post_processing (id, generated_text, patients_predict, top_k, think_text):
        if think_text == 'NA':
            json_pattern = r'{([^}]*)}'
            try:
                all_json_text = re.findall(json_pattern, generated_text)
                if len(all_json_text) > 1:
                    patients_predict[id]['HISTOLOGY'] = 'NA'
                    patients_predict[id]['HISTOLOGY_ACTUAL'] = ','.join(patients_label[id]['HISTOLOGY'])
                    patients_predict[id]['EXPLAIN'] = 'NA'
                    patients_predict[id]['CITE'] = 'NA'
                else:
                    json_text = f'{{{all_json_text[-1]}}}'
                    response_json = json.loads(json_text)
            except:
                patients_predict[id]['HISTOLOGY'] = 'NA'
                patients_predict[id]['HISTOLOGY_ACTUAL'] = ','.join(patients_label[id]['HISTOLOGY'])
                patients_predict[id]['EXPLAIN'] = 'NA'
                patients_predict[id]['CITE'] = 'NA'        
            try:
                patients_predict[id]['HISTOLOGY'] =  response_json['histology'].strip()
                patients_predict[id]['HISTOLOGY_ACTUAL'] = ','.join(patients_label[id]['HISTOLOGY'])
            except:
                patients_predict[id]['HISTOLOGY'] = 'NA'
                patients_predict[id]['HISTOLOGY_ACTUAL'] = ','.join(patients_label[id]['HISTOLOGY'])
            try:
                patients_predict[id]['EXPLAIN'] = response_json['explain'].strip()
            except:
                patients_predict[id]['EXPLAIN'] = 'NA'
            try:
                patients_predict[id]['CITE'] = response_json['cite'].strip()
            except:
                patients_predict[id]['CITE'] = 'NA'
        else:
            json_pattern = r'{([^}]*)}'
            try:
                all_json_text = re.findall(json_pattern, generated_text)
                if len(all_json_text) > 1:
                    patients_predict[id]['HISTOLOGY'] = 'NA'
                    patients_predict[id]['HISTOLOGY_ACTUAL'] = ','.join(patients_label[id]['HISTOLOGY'])
                    patients_predict[id]['THINK'] = 'NA'
                    patients_predict[id]['EXPLAIN'] = 'NA'
                    patients_predict[id]['CITE'] = 'NA'
                else:
                    json_text = f'{{{all_json_text[-1]}}}'
                    response_json = json.loads(json_text)
            except:
                patients_predict[id]['HISTOLOGY'] = 'NA'
                patients_predict[id]['HISTOLOGY_ACTUAL'] = ','.join(patients_label[id]['HISTOLOGY'])
                patients_predict[id]['THINK'] = 'NA'
                patients_predict[id]['EXPLAIN'] = 'NA'
                patients_predict[id]['CITE'] = 'NA'        
            try:
                patients_predict[id]['HISTOLOGY'] =  response_json['histology'].strip()
                patients_predict[id]['HISTOLOGY_ACTUAL'] = ','.join(patients_label[id]['HISTOLOGY'])
            except:
                patients_predict[id]['HISTOLOGY'] = 'NA'
                patients_predict[id]['HISTOLOGY_ACTUAL'] = ','.join(patients_label[id]['HISTOLOGY'])
            try:
                patients_predict[id]['THINK'] = think_text
            except:
                patients_predict[id]['THINK'] = 'NA'
            try:
                patients_predict[id]['EXPLAIN'] = response_json['explain'].strip()
            except:
                patients_predict[id]['EXPLAIN'] = 'NA'
            try:
                patients_predict[id]['CITE'] = response_json['cite'].strip()
            except:
                patients_predict[id]['CITE'] = 'NA'
        for i in range (top_k):
            node = 'SOURCE_NODES_' + str(i+1)
            try:
                patients_predict[id][node] = dict()
                patients_predict[id][node]['metadata'] = response.source_nodes[i].metadata
                patients_predict[id][node]['score'] = response.source_nodes[i].score
                patients_predict[id][node]['text'] = response.source_nodes[i].text
            except:
                patients_predict[id][node] = dict()
                patients_predict[id][node]['metadata'] = 'NA'
                patients_predict[id][node]['score'] = 'NA'
                patients_predict[id][node]['text'] = 'NA'

        # histology code
        pattern = r'M-\d{4}'
        predict = patients_predict[id]['HISTOLOGY']
        matches = re.findall(pattern, predict)
        if len(matches) != 0:
            patients_predict[id]['HISTOLOGY'] = matches[-1].replace('M-', '')
        else:
            pattern = r'\d{4}'
            predict = patients_predict[id]['HISTOLOGY']
            matches = re.findall(pattern, predict)
            if len(matches) != 0:
                patients_predict[id]['HISTOLOGY'] = matches[-1]
            else:
                patients_predict[id]['HISTOLOGY'] = 'NA'
        return patients_predict
    # [Cell 61] 後處理：HISTOLOGY
    # - 解析 LLM 回覆中的形態碼：抓取 'M-xxxx' 或四位數（取最後一個）
    # - 抓不到則回 NA
    # - 保留 SOURCE_NODES_i 溯源


    # In[ ]:


    def write_histology(model_name, reranker, reflection, top_k, patients_predict, beta=1):
        if (reranker==True and reflection==True):
            write_path = f'CSBJ_KMUH_LungCancer_histology_{model_name}_k{top_k*2}_rerank_t{top_k}_reflection_nocot_compact.jsonl'
        elif (reranker==False and reflection==True):
            write_path = f'CSBJ_KMUH_LungCancer_histology_{model_name}_k{top_k}_reflection_nocot_compact.jsonl'
        elif (reranker==True and reflection==False):
            write_path = f'CSBJ_KMUH_LungCancer_histology_{model_name}_k{top_k*2}_rerank_t{top_k}_nocot_compact.jsonl'
        else:
            write_path = f'CSBJ_KMUH_LungCancer_histology_{model_name}_k{top_k}_nocot_compact.jsonl'
        with jsonlines.open(write_path, mode='w') as w:
            for k,v in patients_predict.items():
                w.write(dict([(k, v)]))

        histology_tp, histology_fp, histology_fn = 0, 0, 0
        
        for k,v in patients_label.items():
            histology_predict = patients_predict[k]['HISTOLOGY'].split(',')
            histology_actual = v['HISTOLOGY']
            histology_predict = [item.upper() for item in histology_predict]
            histology_actual = [item.upper() for item in histology_actual]
            
            count_histology_in_actual = len(set(histology_predict) & set(histology_actual))
            count_histology_in_NA = len(set(histology_predict) & set(['NA', 'N/A']))
            count_histology_not_in_actual = len(histology_predict) - count_histology_in_actual - count_histology_in_NA
        
            if  count_histology_in_actual > 0:
                histology_tp += count_histology_in_actual
            if  count_histology_in_NA > 0 :
                histology_fn += count_histology_in_NA
            if  count_histology_not_in_actual > 0:
                histology_fp += count_histology_not_in_actual

        if histology_tp == 0:
            histology_precision = 0
            histology_recall = 0
            histology_fscore = 0
        else:
            histology_precision = histology_tp/(histology_tp+histology_fp)
            histology_recall = histology_tp/(histology_tp+histology_fn)
            histology_fscore = (1+beta**2)*histology_precision*histology_recall/((beta**2)*histology_precision+histology_recall)

        if (reranker==True and reflection==True):
            write_path = write_path = f'CSBJ_KMUH_LungCancer_histology_{model_name}_b{beta}_k{top_k*2}_rerank_t{top_k}_reflection_nocot_compact_eval.txt'
        elif (reranker==False and reflection==True):
            write_path = f'CSBJ_KMUH_LungCancer_histology_{model_name}_b{beta}_k{top_k}_reflection_nocot_compact_eval.txt'
        elif (reranker==True and reflection==False):
            write_path = f'CSBJ_KMUH_LungCancer_histology_{model_name}_b{beta}_k{top_k*2}_rerank_t{top_k}_nocot_compact_eval.txt'
        else:
            write_path = f'CSBJ_KMUH_LungCancer_histology_{model_name}_b{beta}_k{top_k}_nocot_compact_eval.txt'
    
        with open(write_path, 'w', encoding='utf-8') as w:
            w.write('Histology\n')
            w.write(f'\tPrecision: {round(histology_precision, 4)}\n')
            w.write(f'\tRecall: {round(histology_recall, 4)}\n')
            w.write(f'\tF-score: {round(histology_fscore, 4)}\n')
        
        print('Histology\n')
        print(f'Precision: {round(histology_precision, 4)}')
        print(f'Recall: {round(histology_recall, 4)}')
        print(f'F-score: {round(histology_fscore, 4)}')
    # [Cell 62] 輸出與評估：HISTOLOGY
    # - 寫出預測結果，並計算 Precision/Recall/F1
    # - 保存 *eval.txt（檔名包含設定參數）


    # In[ ]:


    def ReflectionWorkflow(query_engine, query, wrong_output, max_retries=3):
        previous_output = wrong_output
        for i in range(max_retries):
            reflection_prompt = """
            Your task is to extract the most accurate {registry_item} information for {cancer_type} based on the provided input. The response must be unique and unambiguous, without multiple options or ambiguities.
            The output must be formatted as a single, valid JSON object, avoiding any additional text, explanations, or multiple options.
            If the required {registry_item} information is not provided, return a JSON object indicating its unavailability and suggest locating another report that contains the necessary registry item.
            Previously, an incorrect response was generated as follows:
            {wrong_answer}
            Ensure the corrected response strictly adheres to the required format and contains no extraneous text or schema repetition.
            """
            # print(f'retry {i+1}')
            reflection_prompt = reflection_prompt.format(
                wrong_answer=previous_output,
                registry_item = registry_item,
                cancer_type = cancer_type,
            )
            prompt = query
            prompt += reflection_prompt
            # print(f'before reflection: {reflection_prompt}\n')
            response = query_engine.query(prompt)
            json_pattern = r'{([^}]*)}'
            generated_text = str(response)
            previous_output = generated_text
            # print(f'after reflection: {generated_text}\n')
            try:
                all_json_text = re.findall(json_pattern, generated_text)
                if len(all_json_text) > 1:
                    continue
                json_text = f'{{{all_json_text[-1]}}}'
                response_json = json.loads(json_text)
                flag = False
                for code in response_json.values():
                    if code == 'NA':
                        flag = True
                        break
                if flag == False:
                    break
            except:
                pass
        return generated_text
    # [Cell 63] 反思機制：HISTOLOGY
    # - 若輸出 NA/格式錯誤 → 反思重試（單一 JSON、最多 3 次）


    # In[ ]:


    '''
    CSBJ KMUH
    Lung Cancer
    '''
    import json
    from tqdm.notebook import tqdm
    from llama_index.core import VectorStoreIndex
    #from llama_index.postprocessor.flag_embedding_reranker import FlagEmbeddingReranker
    from llama_index.postprocessor.flag_embedding_reranker.base import FlagEmbeddingReranker

    '''
    rerank (sim_rerank = 10_5; 20_10; 30_15)
    '''
    top_k_list = [15] # number of source nodes
    model_name = selected_model.split('/')[-1].strip()

    # reranker and reflection
    for item in top_k_list:
        patients_predict = dict()
        reranker = FlagEmbeddingReranker(
            top_n=item,
            model=reranker_model,
        )
        top_k = item*2
        print(f'[Current config]')
        print(f'LLM: {model_name}')
        print(f'Reranker: True')
        print(f'Reflection: True')
        print(f'Retrieve Top-k: {top_k}')
        print(f'Rerank Top-k: {item}')
        for id, docs in tqdm(patients.items()):
            patients_predict[id] = dict()        
            index = VectorStoreIndex.from_documents(docs)
            query_engine = index.as_query_engine(similarity_top_k=top_k, node_postprocessors=[reranker], response_mode="compact") # reranker    
            response = query_engine.query(query)
            if 'DeepSeek-R1' in model_name:
                generated_text = re.sub(r".*?</think>", "", str(response), flags=re.DOTALL)
                think_text = str(response).replace(generated_text, '')
            else:
                generated_text = str(response)
                think_text = 'NA'
            patients_predict = histology_post_processing(id, generated_text, patients_predict, item, think_text) # reranker    
            if patients_predict[id]['HISTOLOGY'] == 'NA':
                generated_text = ReflectionWorkflow(query_engine, query, generated_text)
                patients_predict = histology_post_processing(id, generated_text, patients_predict, item, think_text) # reranker 
        write_histology(model_name, True, True, item, patients_predict)   
    # [Cell 64] 主流程：HISTOLOGY
    # - 索引檢索 → 後處理 → 反思 → 輸出與評估


    # # Grade P
    # #病理分化等級

    # In[ ]:


    def grade_pathological_post_processing (id, generated_text, patients_predict, top_k, think_text):
        if think_text == 'NA':
            json_pattern = r'{([^}]*)}'
            try:
                all_json_text = re.findall(json_pattern, generated_text)
                if len(all_json_text) > 1:
                    patients_predict[id]['GRADE_P'] = 'NA'
                    patients_predict[id]['GRADE_P_ACTUAL'] = ','.join(patients_label[id]['GRADE_P'])
                    patients_predict[id]['EXPLAIN'] = 'NA'
                    patients_predict[id]['CITE'] = 'NA'
                else:
                    json_text = f'{{{all_json_text[-1]}}}'
                    response_json = json.loads(json_text)
            except:
                patients_predict[id]['GRADE_P'] = 'NA'
                patients_predict[id]['GRADE_P_ACTUAL'] = ','.join(patients_label[id]['GRADE_P'])
                patients_predict[id]['EXPLAIN'] = 'NA'
                patients_predict[id]['CITE'] = 'NA'        
            try:
                patients_predict[id]['GRADE_P'] =  response_json['grade pathological'].strip()
                patients_predict[id]['GRADE_P_ACTUAL'] = ','.join(patients_label[id]['GRADE_P'])
            except:
                patients_predict[id]['GRADE_P'] = 'NA'
                patients_predict[id]['GRADE_P_ACTUAL'] = ','.join(patients_label[id]['GRADE_P'])
            try:
                patients_predict[id]['EXPLAIN'] = response_json['explain'].strip()
            except:
                patients_predict[id]['EXPLAIN'] = 'NA'
            try:
                patients_predict[id]['CITE'] = response_json['cite'].strip()
            except:
                patients_predict[id]['CITE'] = 'NA'
        else:
            json_pattern = r'{([^}]*)}'
            try:
                all_json_text = re.findall(json_pattern, generated_text)
                if len(all_json_text) > 1:
                    patients_predict[id]['GRADE_P'] = 'NA'
                    patients_predict[id]['GRADE_P_ACTUAL'] = ','.join(patients_label[id]['GRADE_P'])
                    patients_predict[id]['THINK'] = 'NA'
                    patients_predict[id]['EXPLAIN'] = 'NA'
                    patients_predict[id]['CITE'] = 'NA'
                else:
                    json_text = f'{{{all_json_text[-1]}}}'
                    response_json = json.loads(json_text)
            except:
                patients_predict[id]['GRADE_P'] = 'NA'
                patients_predict[id]['GRADE_P_ACTUAL'] = ','.join(patients_label[id]['GRADE_P'])
                patients_predict[id]['THINK'] = 'NA'
                patients_predict[id]['EXPLAIN'] = 'NA'
                patients_predict[id]['CITE'] = 'NA'        
            try:
                patients_predict[id]['GRADE_P'] =  response_json['grade pathological'].strip()
                patients_predict[id]['GRADE_P_ACTUAL'] = ','.join(patients_label[id]['GRADE_P'])
            except:
                patients_predict[id]['GRADE_P'] = 'NA'
                patients_predict[id]['GRADE_P_ACTUAL'] = ','.join(patients_label[id]['GRADE_P'])
            try:
                patients_predict[id]['THINK'] = think_text
            except:
                patients_predict[id]['THINK'] = 'NA'
            try:
                patients_predict[id]['EXPLAIN'] = response_json['explain'].strip()
            except:
                patients_predict[id]['EXPLAIN'] = 'NA'
            try:
                patients_predict[id]['CITE'] = response_json['cite'].strip()
            except:
                patients_predict[id]['CITE'] = 'NA'
        for i in range (top_k):
            node = 'SOURCE_NODES_' + str(i+1)
            try:
                patients_predict[id][node] = dict()
                patients_predict[id][node]['metadata'] = response.source_nodes[i].metadata
                patients_predict[id][node]['score'] = response.source_nodes[i].score
                patients_predict[id][node]['text'] = response.source_nodes[i].text
            except:
                patients_predict[id][node] = dict()
                patients_predict[id][node]['metadata'] = 'NA'
                patients_predict[id][node]['score'] = 'NA'
                patients_predict[id][node]['text'] = 'NA'
        return patients_predict
    # [Cell 66] 後處理：GRADE_P
    # - 解析 JSON 欄位 'grade pathological'；無/多 JSON → NA
    # - 保存 SOURCE_NODES_i 溯源


    # In[ ]:


    def write_grade_pathological(model_name, reranker, reflection, top_k, patients_predict, beta=1):
        if (reranker==True and reflection==True):
            write_path = f'CSBJ_KMUH_LungCancer_grade_p_{model_name}_k{top_k*2}_rerank_t{top_k}_reflection_nocot_compact.jsonl'
        elif (reranker==False and reflection==True):
            write_path = f'CSBJ_KMUH_LungCancer_grade_p_{model_name}_k{top_k}_reflection_nocot_compact.jsonl'
        elif (reranker==True and reflection==False):
            write_path = f'CSBJ_KMUH_LungCancer_grade_p_{model_name}_k{top_k*2}_rerank_t{top_k}_nocot_compact.jsonl'
        else:
            write_path = f'CSBJ_KMUH_LungCancer_grade_p_{model_name}_k{top_k}_nocot_compact.jsonl'
        with jsonlines.open(write_path, mode='w') as w:
            for k,v in patients_predict.items():
                w.write(dict([(k, v)]))

        grade_p_tp, grade_p_fp, grade_p_fn = 0, 0, 0
        
        for k,v in patients_label.items():
            grade_p_predict = patients_predict[k]['GRADE_P'].split(',')
            grade_p_actual = v['GRADE_P']
            grade_p_predict = [item.upper() for item in grade_p_predict]
            grade_p_actual = [item.upper() for item in grade_p_actual]
            
            count_grade_p_in_actual = len(set(grade_p_predict) & set(grade_p_actual))
            count_grade_p_in_NA = len(set(grade_p_predict) & set(['NA', 'N/A']))
            count_grade_p_not_in_actual = len(grade_p_predict) - count_grade_p_in_actual - count_grade_p_in_NA
        
            if  count_grade_p_in_actual > 0:
                grade_p_tp += count_grade_p_in_actual
            if  count_grade_p_in_NA > 0 :
                grade_p_fn += count_grade_p_in_NA
            if  count_grade_p_not_in_actual > 0:
                grade_p_fp += count_grade_p_not_in_actual

        if grade_p_tp == 0:
            grade_p_precision = 0
            grade_p_recall = 0
            grade_p_fscore = 0
        else:
            grade_p_precision = grade_p_tp/(grade_p_tp+grade_p_fp)
            grade_p_recall = grade_p_tp/(grade_p_tp+grade_p_fn)
            grade_p_fscore = (1+beta**2)*grade_p_precision*grade_p_recall/((beta**2)*grade_p_precision+grade_p_recall)

        if (reranker==True and reflection==True):
            write_path = write_path = f'CSBJ_KMUH_LungCancer_grade_p_{model_name}_b{beta}_k{top_k*2}_rerank_t{top_k}_reflection_nocot_compact_eval.txt'
        elif (reranker==False and reflection==True):
            write_path = f'CSBJ_KMUH_LungCancer_grade_p_{model_name}_b{beta}_k{top_k}_reflection_nocot_compact_eval.txt'
        elif (reranker==True and reflection==False):
            write_path = f'CSBJ_KMUH_LungCancer_grade_p_{model_name}_b{beta}_k{top_k*2}_rerank_t{top_k}_nocot_compact_eval.txt'
        else:
            write_path = f'CSBJ_KMUH_LungCancer_grade_p_{model_name}_b{beta}_k{top_k}_nocot_compact_eval.txt'
    
        with open(write_path, 'w', encoding='utf-8') as w:
            w.write('Grade Pathological\n')
            w.write(f'\tPrecision: {round(grade_p_precision, 4)}\n')
            w.write(f'\tRecall: {round(grade_p_recall, 4)}\n')
            w.write(f'\tF-score: {round(grade_p_fscore, 4)}\n')
        
        print('Grade Pathological\n')
        print(f'Precision: {round(grade_p_precision, 4)}')
        print(f'Recall: {round(grade_p_recall, 4)}')
        print(f'F-score: {round(grade_p_fscore, 4)}')
    # [Cell 67] 輸出與評估：GRADE_P
    # - 寫出每病人預測
    # - 計算 Precision/Recall/F1，並輸出 *eval.txt


    # In[ ]:


    def ReflectionWorkflow(query_engine, query, wrong_output, max_retries=3):
        previous_output = wrong_output
        for i in range(max_retries):
            reflection_prompt = """
            Your task is to extract the most accurate {registry_item} information for {cancer_type} based on the provided input. The response must be unique and unambiguous, without multiple options or ambiguities.
            The output must be formatted as a single, valid JSON object, avoiding any additional text, explanations, or multiple options.
            If the required {registry_item} information is not provided, return a JSON object indicating its unavailability and suggest locating another report that contains the necessary registry item.
            Previously, an incorrect response was generated as follows:
            {wrong_answer}
            Ensure the corrected response strictly adheres to the required format and contains no extraneous text or schema repetition.
            """
            # print(f'retry {i+1}')
            reflection_prompt = reflection_prompt.format(
                wrong_answer=previous_output,
                registry_item = registry_item,
                cancer_type = cancer_type,
            )
            prompt = query
            prompt += reflection_prompt
            # print(f'before reflection: {reflection_prompt}\n')
            response = query_engine.query(prompt)
            json_pattern = r'{([^}]*)}'
            generated_text = str(response)
            previous_output = generated_text
            # print(f'after reflection: {generated_text}\n')
            try:
                all_json_text = re.findall(json_pattern, generated_text)
                if len(all_json_text) > 1:
                    continue
                json_text = f'{{{all_json_text[-1]}}}'
                response_json = json.loads(json_text)
                flag = False
                for code in response_json.values():
                    if code == 'NA':
                        flag = True
                        break
                if flag == False:
                    break
            except:
                pass
        return generated_text
    # [Cell 68] 反思機制：GRADE_P
    # - 若 NA 或規格不符 → 反思重試（單一 JSON、最多 3 次）


    # In[ ]:


    '''
    CSBJ KMUH
    Lung Cancer
    '''
    import json
    from tqdm.notebook import tqdm
    from llama_index.core import VectorStoreIndex
    #from llama_index.postprocessor.flag_embedding_reranker import FlagEmbeddingReranker
    from llama_index.postprocessor.flag_embedding_reranker.base import FlagEmbeddingReranker

    '''
    rerank (sim_rerank = 10_5; 20_10; 30_15)
    '''
    top_k_list = [15] # number of source nodes
    model_name = selected_model.split('/')[-1].strip()

    # reranker and reflection
    for item in top_k_list:
        patients_predict = dict()
        reranker = FlagEmbeddingReranker(
            top_n=item,
            model=reranker_model,
        )
        top_k = item*2
        print(f'[Current config]')
        print(f'LLM: {model_name}')
        print(f'Reranker: True')
        print(f'Reflection: True')
        print(f'Retrieve Top-k: {top_k}')
        print(f'Rerank Top-k: {item}')
        for id, docs in tqdm(patients.items()):
            patients_predict[id] = dict()        
            index = VectorStoreIndex.from_documents(docs)
            query_engine = index.as_query_engine(similarity_top_k=top_k, node_postprocessors=[reranker], response_mode="compact") # reranker    
            response = query_engine.query(query)
            if 'DeepSeek-R1' in model_name:
                generated_text = re.sub(r".*?</think>", "", str(response), flags=re.DOTALL)
                think_text = str(response).replace(generated_text, '')
            else:
                generated_text = str(response)
                think_text = 'NA'
            patients_predict = grade_pathological_post_processing(id, generated_text, patients_predict, item, think_text) # reranker    
            if patients_predict[id]['GRADE_P'] == 'NA':
                generated_text = ReflectionWorkflow(query_engine, query, generated_text)
                patients_predict = grade_pathological_post_processing(id, generated_text, patients_predict, item, think_text) # reranker 
        write_grade_pathological(model_name, True, True, item, patients_predict)   
    # [Cell 69] 主流程：GRADE_P
    # - 索引檢索 → 後處理 → 必要時反思 → 輸出與評估
    # ===== Minimal entry for API integration =====

#新加的部分


from typing import Any, List, Dict, Optional
import json, re
import torch

from llama_index.core import Document, VectorStoreIndex, Settings, PromptTemplate
from llama_index.llms.huggingface import HuggingFaceLLM
from llama_index.embeddings.huggingface import HuggingFaceEmbedding
from llama_index.postprocessor.flag_embedding_reranker import FlagEmbeddingReranker

#改ollama地端api方式
_HF_MODEL_ID = "microsoft/Phi-3-mini-4k-instruct"  
_EMBED_MODEL_ID = "BAAI/bge-m3"                    

# ==== 要求模型輸出嚴格的 JSON ====
_SYSTEM_PROMPT = (
    "You are a medical coding assistant for cancer registry. "
    "Respond with ONE and ONLY ONE compact JSON object. No markdown, no prose, no extra text."
)
_QUERY_WRAPPER = PromptTemplate("{query_str}")

# ====== 初始化 LLM/Embedding（僅第一次呼叫時執行） ======
def _ensure_llm_and_embed_once():
    if getattr(Settings, "_cr_inited_api_v3", False):
        return

    if not torch.cuda.is_available():
        raise RuntimeError("CUDA GPU 未啟用，請確認環境")

    try:
        # 嘗試使用 4bit 量化
        from transformers import BitsAndBytesConfig
        quant = BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_quant_type="nf4",
            bnb_4bit_use_double_quant=True,
            bnb_4bit_compute_dtype=torch.float16,
        )
        llm = HuggingFaceLLM(
            model_name=_HF_MODEL_ID,
            tokenizer_name=_HF_MODEL_ID,
            device_map="auto",
            context_window=4096,
            max_new_tokens=256,
            generate_kwargs={"do_sample": False},
            system_prompt=_SYSTEM_PROMPT,
            query_wrapper_prompt=_QUERY_WRAPPER,
            model_kwargs={"quantization_config": quant, "torch_dtype": torch.float16},
        )
        print("[CR] 已用 GPU 4bit 量化載入 LLM")
    except Exception as e:
        # 如果 4bit 載入失敗，改回全精度 GPU
        print(f"[CR] 4bit 載入失敗，改用全精度 GPU: {e}")
        llm = HuggingFaceLLM(
            model_name=_HF_MODEL_ID,
            tokenizer_name=_HF_MODEL_ID,
            device_map="auto",
            context_window=4096,
            max_new_tokens=256,
            generate_kwargs={"do_sample": False},
            system_prompt=_SYSTEM_PROMPT,
            query_wrapper_prompt=_QUERY_WRAPPER,
            model_kwargs={"torch_dtype": torch.float16},
        )

    try:
        embed = HuggingFaceEmbedding(model_name=_EMBED_MODEL_ID)
    except Exception:
        # 如果主要嵌入模型失敗，退回 MiniLM
        embed = HuggingFaceEmbedding(model_name="sentence-transformers/all-MiniLM-L6-v2")

    Settings.llm = llm
    Settings.embed_model = embed
    Settings._cr_inited_api_v3 = True


# ====== 將輸入的多份報告轉成 LlamaIndex 的 Document ======
def _item_to_documents(item: dict) -> List[Document]:
    docs: List[Document] = []
    for r in item.get("Reports", []) or []:
        txt = (r.get("ReportContent") or "").strip()
        if not txt:
            continue
        docs.append(Document(
            text=txt,
            metadata={
                "exam_name": r.get("Exam_Name") or "",
                "exam_date": r.get("Exam_Date") or r.get("ClinicBookDate") or "",
                "report_type": str(r.get("Report_Type", "")),
                "report_id": r.get("Report_ID") or "",
                "appointment_id": r.get("Appointment_ID") or "",
            }
        ))
    if not docs:
        # 如果完全沒報告，補一份空報告
        docs.append(Document(text="No report content provided.", metadata={"report_type": "NA"}))
    return docs


# ====== 工具：從模型回覆抓第一個 JSON ======
def _extract_first_json_obj(text: str) -> str:
    if not text:
        return ""
    s = text.find("{")
    if s == -1:
        return ""
    stack = 0
    for i in range(s, len(text)):
        if text[i] == "{":
            stack += 1
        elif text[i] == "}":
            stack -= 1
            if stack == 0:
                return text[s:i+1].strip()
    return text[s:].strip()

# ====== 工具：容錯 JSON parser（修復常見錯誤） ======
def _json_load_relaxed(s: str) -> Optional[dict]:
    if not s:
        return None
    txt = s.strip()
    txt = re.sub(r'(?m)^\s*\d+\s*$', '', txt)  # 移除單獨行號
    txt = txt.replace("\x00", "")
    candidates = [
        txt,
        txt.replace("“", "\"").replace("”", "\"").replace("’", "'"),
        re.sub(r",\s*([}\]])", r"\1",
               txt.replace("“", "\"").replace("”", "\"").replace("’", "'")),
    ]
    for c in candidates:
        try:
            return json.loads(c)
        except Exception:
            continue
    return None


# ====== 後處理（當舊版不存在時使用） ======
def _canon_psl(d: dict) -> dict:
    """Primary site / Laterality 正規化"""
    out = {}
    for k in d.keys():
        kn = k.strip().lower().replace("_"," ").replace("-", " ")
        if kn == "primary site":
            out["primary site"] = str(d[k]).upper()
        elif kn == "laterality":
            val = str(d[k]).strip()
            map_lat = {
                "right":"1","left":"2","unilateral unknown":"3","bilateral":"4",
                "右":"1","左":"2","雙側":"4","兩側":"4"
            }
            out["laterality"] = map_lat.get(val.lower(), val)
    return out

def _canon_histology(d: dict) -> dict:
    """Histology 正規化"""
    v = str(d.get("histology") or d.get("Histology") or "").strip().lower()
    if "adeno" in v: v = "Adenocarcinoma"
    elif "squamous" in v: v = "Squamous cell carcinoma"
    elif "small" in v: v = "Small cell carcinoma"
    else: v = v.title() if v else "NA"
    return {"histology": v}

def _canon_tnm(d: dict) -> dict:
    """TNM 正規化，並自動補 P 前綴"""
    def up(v: Any) -> str:
        return str(v).strip().upper()
    t = up(d.get("pathologic T","") or d.get("T",""))
    n = up(d.get("pathologic N","") or d.get("N",""))
    m = up(d.get("pathologic M","") or d.get("M",""))
    # 自動補前綴
    if re.fullmatch(r"T\d[A-B]?", t): t = "P" + t
    if re.fullmatch(r"N[0-3]", n):    n = "P" + n
    if m in {"M0","M1"}:              m = "P" + m
    T_SET = {"PT1A","PT1B","PT2A","PT2B","PT3","PT4","X"}
    N_SET = {"PN0","PN1","PN2","PN3","X"}
    M_SET = {"PM0","PM1","B"}
    if t not in T_SET: t = "X"
    if n not in N_SET: n = "X"
    if m not in M_SET: m = "B"
    return {"pathologic T": t, "pathologic N": n, "pathologic M": m}

def _canon_tsize(d: dict) -> dict:
    """腫瘤大小正規化，固定輸出 mm"""
    v = str(d.get("tumor size","") or d.get("TSIZE","") or "").strip()
    m = re.search(r'(\d+(?:\.\d+)?)\s*(cm|mm)\b', v, re.I)
    if m:
        val, unit = m.groups()
        mm = float(val) * (10 if unit.lower()=="cm" else 1)
        v = f"{int(round(mm))}"   # 固定輸出整數 mm
    return {"tumor size": v if v else "NA"}

def _canon_nodes(d: dict) -> dict:
    """淋巴結檢查/陽性數正規化，必須兩位數，否則補 99"""
    exm = str(d.get("regional lymph nodes examined","") or "").strip()
    pos = str(d.get("regional lymph nodes positive","") or "").strip()
    def two(s): return s if re.fullmatch(r"\d{2}", s or "") else "99"
    return {"regional lymph nodes examined": two(exm),
            "regional lymph nodes positive": two(pos)}


# ====== Prompt 樣板 ======
def _prompt_psl(text: str) -> str: return f"Extract primary site and laterality. Return JSON only.\nReports:\n{text}"
def _prompt_histology(text: str) -> str: return f"Extract histology. Return JSON only.\nReports:\n{text}"
def _prompt_tnm(text: str) -> str: return f"Extract pathologic TNM. Return JSON only.\nReports:\n{text}"
def _prompt_tsize(text: str) -> str: return f"Extract tumor size. Return JSON only.\nReports:\n{text}"
def _prompt_nodes(text: str) -> str: return f"Extract lymph nodes. Return JSON only.\nReports:\n{text}"


# ====== 舊後處理的保底全域與 slots 初始化 ======
try:
    patients_label  # noqa: F821
except NameError:
    patients_label = {}

def _ensure_pid_slots(predict: Dict[str, Dict[str, str]], pid: str) -> None:
    """確保每個病人的 dict 有需要的 key，避免舊後處理 KeyError"""
    if pid not in predict:
        predict[pid] = {}
    default_keys = [
        "CASITE", "LATERALITY", "HISTOLOGY",
        "PATH_T", "PATH_N", "PATH_M",
        "TSIZE", "NODE_EXAMINED", "NODE_POSITIVE",
        "EXPLAIN", "CITE"
    ]
    for k in default_keys:
        predict[pid].setdefault(k, "NA")


# ====== 主流程：優先舊後處理，缺少時退回 _canon_* ======
def run_pipeline(items: Any):
    """
    主 API 執行流程：
    1. 初始化 LLM/Embedding
    2. 對每個病人建立索引與查詢
    3. 依序問 5 類問題（PSL/Histology/TNM/TSIZE/Nodes）
    4. 嘗試呼叫舊後處理；若不存在則退回 _canon_*。
    5. 回傳結果
    """
    _ensure_llm_and_embed_once()

    if isinstance(items, dict):
        items = [items]

    reranker = FlagEmbeddingReranker(model="BAAI/bge-reranker-v2-m3", top_n=5)
    top_k = 5
    think_text = "NA"
    patients_predict: Dict[str, Dict[str, str]] = {}

    for it in items:
        pid: str = it.get("Patient_ID", "NA")
        docs = _item_to_documents(it)
        _ensure_pid_slots(patients_predict, pid)

        # 建立 LlamaIndex 向量索引與查詢引擎
        index = VectorStoreIndex.from_documents(docs)
        query_engine = index.as_query_engine(
            similarity_top_k=8,
            postprocessors=[reranker],
            response_mode="compact",
        )
        merged_text = "\n".join([d.text for d in docs])[:4000]

        # 1) Primary site + Laterality
        raw_psl = str(query_engine.query(_prompt_psl(merged_text)))
        try:
            primary_site_laterality_post_processing(pid, raw_psl, patients_predict, top_k, think_text)  # noqa: F821
        except NameError:
            js = _json_load_relaxed(_extract_first_json_obj(raw_psl)) or {}
            can = _canon_psl(js)
            patients_predict[pid]["CASITE"] = can.get("primary site","NA")
            patients_predict[pid]["LATERALITY"] = can.get("laterality","NA")

        # 2) Histology
        raw_histo = str(query_engine.query(_prompt_histology(merged_text)))
        try:
            histology_post_processing(pid, raw_histo, patients_predict, top_k, think_text)  # noqa: F821
        except NameError:
            js = _json_load_relaxed(_extract_first_json_obj(raw_histo)) or {}
            patients_predict[pid]["HISTOLOGY"] = _canon_histology(js).get("histology","NA")

        # 3) Pathologic TNM
        raw_tnm = str(query_engine.query(_prompt_tnm(merged_text)))
        try:
            pathologic_TNM_post_processing(pid, raw_tnm, patients_predict, top_k, think_text)  # noqa: F821
        except NameError:
            js = _json_load_relaxed(_extract_first_json_obj(raw_tnm)) or {}
            can = _canon_tnm(js)
            patients_predict[pid]["PATH_T"] = can.get("pathologic T","NA")
            patients_predict[pid]["PATH_N"] = can.get("pathologic N","NA")
            patients_predict[pid]["PATH_M"] = can.get("pathologic M","NA")

        # 4) Tumor size
        raw_tsize = str(query_engine.query(_prompt_tsize(merged_text)))
        try:
            tumor_size_post_processing(pid, raw_tsize, patients_predict, top_k, think_text)  # noqa: F821
        except NameError:
            js = _json_load_relaxed(_extract_first_json_obj(raw_tsize)) or {}
            patients_predict[pid]["TSIZE"] = _canon_tsize(js).get("tumor size","NA")

        # 5) Lymph nodes
        raw_nodes = str(query_engine.query(_prompt_nodes(merged_text)))
        try:
            node_examined_positive_post_processing(pid, raw_nodes, patients_predict, top_k, think_text)  # noqa: F821
        except NameError:
            js = _json_load_relaxed(_extract_first_json_obj(raw_nodes)) or {}
            can = _canon_nodes(js)
            patients_predict[pid]["NODE_EXAMINED"] = can.get("regional lymph nodes examined","NA")
            patients_predict[pid]["NODE_POSITIVE"] = can.get("regional lymph nodes positive","NA")

    #  組合回傳結果
    results = []
    for it in items:
        pid = it.get("Patient_ID", "NA")
        pred = patients_predict.get(pid, {})
        results.append({
            "Patient_ID": pid,
            "predictions": {
                "CASITE":     pred.get("CASITE","NA"),
                "LATERALITY": pred.get("LATERALITY","NA"),
                "HISTOLOGY":  pred.get("HISTOLOGY","NA"),
                "PATH_T":     pred.get("PATH_T","NA"),
                "PATH_N":     pred.get("PATH_N","NA"),
                "PATH_M":     pred.get("PATH_M","NA"),
                "TSIZE":      pred.get("TSIZE","NA"),
                # "NODE_EXAMINED": pred.get("NODE_EXAMINED","NA"),
                # "NODE_POSITIVE": pred.get("NODE_POSITIVE","NA"),
            }
        })
    return {"results": results}