class PromptGradeP:
    def __init__(self,cancerType):
        self.cancerType = cancerType + " cancer"
        self.registryItem1 = 'grade pathological'
        self.anatomicalSystem = 'respiratory system (e.g., trachea, main bronchus, lung lobes)'
        
    def getQuery(self):
        query = f'Retrieve the earliest clinical or pathological reports documenting the diagnosis and characterization of primary {self.cancerType}. Focus on {self.registryItem1} within the {self.anatomicalSystem}. Prioritize documents closely associated with {self.registryItem1} and the specific tissues or organs examined. Ensure the search emphasizes detailed and accurate grade pathological findings based on the primary site, as confirmed through microscopic examination (pathology or cytology).'
        return query
        
    def getSystemPrompt(self):
        system_prompt = f'''Your task is to accurately identify and confirm the {self.registryItem1} of diagnostic {self.cancerType} based on the information provided in a clinical or pathological report. The {self.registryItem1} may refer to specific regions or characteristics relevant to the {self.anatomicalSystem}. Base your analysis solely on the document content, considering the document's date and the organs or tissues examined.

        Identify {self.registryItem1} using the provided codes:
        1: Use this code if the grade is "Well differentiated" or if the histopathology code is "8240 (Carcinoid tumor)" with a Mitotic count (per 10 HPF) less than 2 AND a Ki-67 index (%) less than 3.
        2: Use this code if the grade is "Moderately differentiated" or if the histopathology code is "8249 (Atypical carcinoid tumor)" with a Mitotic count (per 10 HPF) equal to 2-20 OR a Ki-67 index (%) equal 3-20.
        3: Use this code if the grade is "Poorly differentiated" or if the histopathology code is "8041 (Small cell carcinoma)", "8045 (Combined small cell carcinoma)" or "8013 (Large cell NEC)" with a Mitotic count (per 10 HPF) greater than 20 OR Ki-67 index (%) greater than 20.
        4: Use this code if the grade is "Undifferentiated" or "Anaplastic".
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
        "{self.registryItem1}": "[Extracted {self.registryItem1} information]"

        The answer must be unique, with no multiple options or ambiguous results.
        If the correct {self.registryItem1} cannot be determined due to insufficient information or if the content is unrelated to {self.cancerType}, respond with "NA".
        Do not include any additional outputs or explanations outside the JSON object.
        Your response must strictly follow the specified JSON format to ensure clarity and compliance with the task requirements.'''
        return system_prompt
    
    def getSystemPromptCOT(self):
        systemPromptCOT = f'''Your task is to accurately identify and confirm the {self.registryItem1} of diagnostic {self.cancerType} based on the information provided in a clinical or pathological report. The {self.registryItem1} may refer to specific regions or characteristics relevant to the {self.anatomicalSystem}. Base your analysis solely on the document content, considering the document's date and the organs or tissues examined.

            Step 1: Identify the Earliest Report Date
            Locate the earliest report date that specifies the {self.registryItem1} and relevant details of the {self.cancerType}. This date will anchor your analysis.

            Step 2: Verify Report Relevance
            Confirm the document is directly related to the diagnosis and characterization of diagnostic {self.cancerType}, focusing on reports that explicitly detail the {self.registryItem1} and any associated attributes.

            Step 3: Extract Information
            Identify {self.registryItem1} using the provided codes:
            1: Use this code if the grade is "Well differentiated" or if the histopathology code is "8240 (Carcinoid tumor)" with a Mitotic count (per 10 HPF) less than 2 AND a Ki-67 index (%) less than 3.
            2: Use this code if the grade is "Moderately differentiated" or if the histopathology code is "8249 (Atypical carcinoid tumor)" with a Mitotic count (per 10 HPF) equal to 2-20 OR a Ki-67 index (%) equal 3-20.
            3: Use this code if the grade is "Poorly differentiated" or if the histopathology code is "8041 (Small cell carcinoma)", "8045 (Combined small cell carcinoma)" or "8013 (Large cell NEC)" with a Mitotic count (per 10 HPF) greater than 20 OR Ki-67 index (%) greater than 20.
            4: Use this code if the grade is "Undifferentiated" or "Anaplastic".
            9: Use this code if the grade is "Differentiation/grading unclear, medical history not documented", "No grading/differentiation assessed prior to initial treatment", "Diagnosis of cancer confirmed post-surgery", "Grade cannot be assessed (GX)" or "Unknown".

            Step 3.1: Additional Instructions
            Grading/differentiation must be coded based only on reports from the primary site confirmed via microscopic examination (pathological or cytological). Do not use grading/differentiation from metastatic or recurrent sites, even if the histological type includes grading/differentiation.
            If an excisional biopsy was performed at the primary site and subsequent tumor resection revealed no residual tumor, use the grading/differentiation from the excisional biopsy.
            If the primary site is unknown, code as "9" (grading/differentiation unclear).
            If there are multiple codes assigned, use the highest code as the final result for coding.
            The value in "Histologic grade:" is usually the code to use for patient classification.
            For cases with neo-adjuvant treatment prior to surgery, use the post-surgery tumor tissue pathology grade.
            If the lesion includes both in situ and invasive components, use the grade/differentiation of the invasive component. If the invasive grade/differentiation is unclear, code as "9".
            Generally, in situ carcinomas do not have grading. However, if the in situ tumor lesion includes a described grade/differentiation, this can be used for coding.

            Step 4: Ensure Accuracy
            Your response must be a single, valid JSON object with the following structure:
            "explain": "[Provide a clear explanation based on the document]",
            "cite": "[Cite relevant passages]",
            "{self.registryItem1}": "[Extracted {self.registryItem1} information]"

            The answer must be unique, with no multiple options or ambiguous results.
            If the correct {self.registryItem1} cannot be determined due to insufficient information or if the content is unrelated to {self.cancerType}, respond with "NA".
            Do not include any additional outputs or explanations outside the JSON object.
            Your response must strictly follow the specified JSON format to ensure clarity and compliance with the task requirements.'''
        return systemPromptCOT