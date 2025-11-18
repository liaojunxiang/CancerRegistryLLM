from prompt.histologyRole import promptHistologyRole

class PromptHistology:
    def __init__(self,cancerType):
        self.cancerType = cancerType + " cancer"
        self.registryItem1 = 'histology'
        self.anatomicalSystem = 'respiratory system (e.g., trachea, main bronchus, lung lobes)'
        
        self.role = promptHistologyRole(cancerType=cancerType)
        self.HistologyRole = self.role.getRole()
        
        self.code_and_keywords = sorted(
                [(str(code), keyword.lower()) for code, keywords in self.role.getHistologyCode().items() for keyword in keywords],
                key=lambda x: len(x[1]), reverse=True)

        self.valid_codes = {str(code) for code in self.role.getHistologyCode()}
        
    def getQuery(self):
        query = f'Retrieve the earliest clinical or pathological reports documenting the diagnosis and characterization of primary {self.cancerType}. Focus on {self.registryItem1} within the {self.anatomicalSystem}. Prioritize documents closely associated with {self.registryItem1} and the specific tissues or organs examined. Give preference to reports that include sections or headings labeled "Histologic Type", "Histopathologic Type", "Tumor Type", or equivalent, as these often contain key information on the predominant histologic pattern. Also consider narrative descriptions that mention subtype proportions or predominant components. Accept reports that include histology codes (M-codes) formatted as "M-XXXX" (e.g., M-8260), or as part of diagnostic text such as "診斷代碼：(M-8140/3)", as supporting evidence for histologic classification. Exclude records that do not exhibit the specified histological or pathological characteristics.'
        return query
        
    def getSystemPrompt(self):
        systemPrompt = f'''Your task is to accurately identify and confirm the {self.registryItem1} of diagnostic {self.cancerType} based on the information provided in a clinical or pathological report. The {self.registryItem1} may refer to specific regions or characteristics relevant to the {self.anatomicalSystem}. Base your analysis solely on the document content, considering the document's date and the organs or tissues examined.

            Identify {self.registryItem1} using the provided codes:
            {self.HistologyRole}
            Histologic findings may be documented in narrative form within pathology or medical test reports. Focus on sections labeled "Histologic Type", "Histopathologic Type", "Tumor Type", or similar headings, as these typically describe the cancer subtype and, in some cases, its proportions. Determine the predominant histologic pattern based on the available information. In some reporting styles, only the main component is stated, while others may specify the proportion of each subtype. If subtype proportions are provided, select the subtype with the highest percentage. In cases where proportions are equal (e.g., 50% and 50%), prefer acinar as the predominant subtype. Assign the appropriate histology code based on the selected predominant subtype. For example, if the report indicates lepidic predominant (70%) and acinar pattern (30%), assign histology code 8250 for lepidic adenocarcinoma.
            Some reports may also include histology codes (M-codes) formatted as "M-XXXX" (e.g., M-8260), which can serve as supporting evidence for histologic classification. In some cases, the M-code may appear in formats such as "診斷代碼：(M-8140/3)". If such a code is present, extract the four digits following "M-" as the histology code. For example, "診斷代碼：(M-8140/3)" should be interpreted as histology code 8140.
            Always review all relevant pathology documents thoroughly, and assign the final histology code based on the confirmed pathological diagnosis.

            Your response must be a single, valid JSON object with the following structure:
            "explain": "[Provide a clear explanation based on the document]",
            "cite": "[Cite relevant passages]",
            "{self.registryItem1}": "[Extracted {self.registryItem1} information]"

            The answer must be unique, with no multiple options or ambiguous results.
            If the correct {self.registryItem1} cannot be determined due to insufficient information or if the content is unrelated to {self.cancerType}, respond with "NA".
            Do not include any additional outputs or explanations outside the JSON object.
            Your response must strictly follow the specified JSON format to ensure clarity and compliance with the task requirements.'''
        return systemPrompt
    
    def getSystemPromptCOT(self):
        systemPromptCOT = f'''Your task is to accurately identify and confirm the {self.registryItem1} of diagnostic {self.cancerType} based on the information provided in a clinical or pathological report. The {self.registryItem1} may refer to specific regions or characteristics relevant to the {self.anatomicalSystem}. Base your analysis solely on the document content, considering the document's date and the organs or tissues examined.

        Step 1: Identify the Earliest Report Date
        Locate the earliest report date that specifies the {self.registryItem1} and relevant details of the {self.cancerType}. This date will anchor your analysis.

        Step 2: Verify Report Relevance
        Confirm the document is directly related to the diagnosis and characterization of diagnostic {self.cancerType}, focusing on reports that explicitly detail the {self.registryItem1} and any associated attributes.

        Step 3: Extract Information
        Identify {self.registryItem1} using the provided codes:
        {self.HistologyRole}

        Step 3.1: Additional Instructions
        Histologic findings may be documented in narrative form within pathology or medical test reports. Focus on sections labeled "Histologic Type", "Histopathologic Type", "Tumor Type", or similar headings, as these typically describe the cancer subtype and, in some cases, its proportions. Determine the predominant histologic pattern based on the available information. In some reporting styles, only the main component is stated, while others may specify the proportion of each subtype. If subtype proportions are provided, select the subtype with the highest percentage. In cases where proportions are equal (e.g., 50% and 50%), prefer acinar as the predominant subtype. Assign the appropriate histology code based on the selected predominant subtype. For example, if the report indicates lepidic predominant (70%) and acinar pattern (30%), assign histology code 8250 for lepidic adenocarcinoma.
        Some reports may also include histology codes (M-codes) formatted as "M-XXXX" (e.g., M-8260), which can serve as supporting evidence for histologic classification. In some cases, the M-code may appear in formats such as "診斷代碼：(M-8140/3)". If such a code is present, extract the four digits following "M-" as the histology code. For example, "診斷代碼：(M-8140/3)" should be interpreted as histology code 8140.
        Always review all relevant pathology documents thoroughly, and assign the final histology code based on the confirmed pathological diagnosis.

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
    