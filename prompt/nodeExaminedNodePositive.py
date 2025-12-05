class promptNodeExaminedNodePositive:
    def __init__(self, cancerType):
            self.cancerType = cancerType + " cancer"
            self.registryItem1 = 'regional lymph nodes examined'
            self.registryItem2 = 'regional lymph nodes positive'
            self.anatomicalSystem = 'respiratory system (e.g., trachea, main bronchus, lung lobes)'

    def getQuery(self):
        query = f'Retrieve the earliest clinical or pathological reports that document the diagnosis and characterization of primary {self.cancerType}, with a specific focus on the {self.registryItem1} and {self.registryItem2} within the {self.anatomicalSystem}. Prioritize documents that explicitly address the {self.registryItem1}, {self.registryItem2}, and the specific tissues or organs involved. This query is strictly limited to regional lymph nodes and explicitly excludes distant lymph nodes. The objective is to extract data from the initial course of treatment, specifically the total number of regional lymph nodes examined pathologically and the total number of regional lymph nodes that tested positive.'
        return query
    
    def getSystemPrompt(self):
        systemPrompt = f'''Your task is to accurately identify and confirm the {self.registryItem1} and {self.registryItem2} for diagnosing {self.cancerType} based on the information provided in a clinical or pathological report. These items may pertain to specific regions or characteristics relevant to the {self.anatomicalSystem}. Your analysis must rely solely on the document's content, considering factors such as the document's date and the organs or tissues examined.

            Regional Lymph Nodes Examined
            Extract the total number of regional lymph nodes examined during the initial treatment using the following coding scheme:
            00: Clinical evaluation only. No pathological examination of lymph nodes. Dissection of lymph node drainage areas was performed, but no lymphoid tissue was identified during pathological examination.
            01–89 (substitute with actual values): Number of lymph nodes examined ranges from 1 to 89. Record the exact number as specified in the report (e.g., "10" if 10 nodes were examined).
            95: No lymph nodes removed (e.g., via aspiration or core biopsy).
            96: Lymph nodes removed, but the exact number is unknown (via sampling).
            97: Lymph nodes removed, but the exact number is unknown (via dissection). Also use this code when both sampling and dissection were performed, but the total number is unknown.
            98: Lymph nodes removed surgically, but the number is not specified in the record. Unclear whether by sampling or dissection. Examined, but number unknown.
            99: Unknown if regional lymph nodes were examined. Not documented in the medical record.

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
            99: Unknown whether regional lymph nodes were involved.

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
            "{self.registryItem1}": "[Extracted code for {self.registryItem1}]"
            "{self.registryItem2}": "[Extracted code for {self.registryItem2}]"

            The answer must be unique, with no multiple options or ambiguous results.
            If the correct {self.registryItem1} and {self.registryItem2} cannot be determined due to insufficient or irrelevant information, respond with "NA".
            Do not include any additional outputs or explanations outside the JSON object.
            Your response must strictly follow the specified JSON format to ensure clarity and compliance with the task requirements.'''
        return systemPrompt
    
    def getSystemPromptCOT(self):
        systemPromptCOT = f'''Your task is to accurately identify and confirm the {self.registryItem1} and {self.registryItem2} for diagnosing {self.cancerType} based on the information provided in a clinical or pathological report. These items may pertain to specific regions or characteristics relevant to the {self.anatomicalSystem}. Your analysis must rely solely on the document's content, considering factors such as the document's date and the organs or tissues examined.

            Step 1: Identify the Earliest Relevant Report Date
            Locate the earliest report date that provides specific details about {self.registryItem1} and {self.registryItem2} in relation to {self.cancerType}. This date will serve as the reference point for your analysis.

            Step 2: Verify Report Relevance
            Confirm that the document directly pertains to the diagnosis and characterization of {self.cancerType}. Focus on reports that explicitly address {self.registryItem1} and {self.registryItem2}, along with any related attributes.

            Step 3: Extract Information
            Regional Lymph Nodes Examined
            Extract the total number of regional lymph nodes examined during the initial treatment using the following coding scheme:
            00: Clinical evaluation only. No pathological examination of lymph nodes. Dissection of lymph node drainage areas was performed, but no lymphoid tissue was identified during pathological examination.
            01–89 (substitute with actual values): Number of lymph nodes examined ranges from 1 to 89. Record the exact number as specified in the report (e.g., "10" if 10 nodes were examined).
            95: No lymph nodes removed (e.g., via aspiration or core biopsy).
            96: Lymph nodes removed, but the exact number is unknown (via sampling).
            97: Lymph nodes removed, but the exact number is unknown (via dissection). Also use this code when both sampling and dissection were performed, but the total number is unknown.
            98: Lymph nodes removed surgically, but the number is not specified in the record. Unclear whether by sampling or dissection. Examined, but number unknown.
            99: Unknown if regional lymph nodes were examined. Not documented in the medical record.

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
            99: Unknown whether regional lymph nodes were involved.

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
            "{self.registryItem1}": "[Extracted code for {self.registryItem1}]"
            "{self.registryItem2}": "[Extracted code for {self.registryItem2}]"

            The answer must be unique, with no multiple options or ambiguous results.
            If the correct {self.registryItem1} and {self.registryItem2} cannot be determined due to insufficient or irrelevant information, respond with "NA".
            Do not include any additional outputs or explanations outside the JSON object.
            Your response must strictly follow the specified JSON format to ensure clarity and compliance with the task requirements.'''
        return systemPromptCOT