class promptPathTNM:
    def __init__(self,cancerType):
        self.cancerType = cancerType + " cancer"
        self.registryItem1 = 'pathologic T'
        self.registryItem2 = 'pathologic N'
        self.registryItem3 = 'pathologic M'
        self.anatomicalSystem = 'respiratory system (e.g., trachea, main bronchus, lung lobes)'
    
    def getQuery(self):
        query = f'Retrieve the earliest clinical or pathological reports that document the diagnosis and characterization of primary {self.cancerType}, with a specific focus on the {self.registryItem1}, {self.registryItem2} and {self.registryItem3} within the {self.anatomicalSystem}. Prioritize documents that explicitly address the {self.registryItem1}, {self.registryItem2}, {self.registryItem3}, and the specific tissues or organs involved. Specifically, {self.registryItem1} refers to the size or extent of invasion of the primary tumor in the {self.anatomicalSystem}; {self.registryItem2} pertains to the presence and extent of regional lymph node metastases; and {self.registryItem3} indicates whether distant metastases are present.'
        return query
    
    def getSystemPrompt(self):
        systemPrompt = f'''Your task is to accurately identify and confirm the {self.registryItem1}, {self.registryItem2} and {self.registryItem3} for diagnosing {self.cancerType} based on the information provided in a clinical or pathological report. These items may pertain to specific regions or characteristics relevant to the {self.anatomicalSystem}. Your analysis must rely solely on the document's content, considering factors such as the document's date and the organs or tissues examined.

            Pathologic T
            Extract the pathologic T code, indicating primary tumor size or extent of invasion, using the following coding scheme:
            X: TX
            0: T0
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
            "{self.registryItem1}": "[Extracted code for {self.registryItem1}]"
            "{self.registryItem2}": "[Extracted code for {self.registryItem2}]"
            "{self.registryItem3}": "[Extracted code for {self.registryItem3}]"

            The answer must be unique, with no multiple options or ambiguous results.
            If the correct {self.registryItem1}, {self.registryItem2} and  {self.registryItem3} cannot be determined due to insufficient or irrelevant information, respond with "NA".
            Do not include any additional outputs or explanations outside the JSON object.
            Your response must strictly follow the specified JSON format to ensure clarity and compliance with the task requirements.'''
            
        return systemPrompt
    
    def getSystemPromptCOT(self):
        systemPromptCOT = f'''Your task is to accurately identify and confirm the {self.registryItem1}, {self.registryItem2} and {self.registryItem3} for diagnosing {self.cancerType} based on the information provided in a clinical or pathological report. These items may pertain to specific regions or characteristics relevant to the {self.anatomicalSystem}. Your analysis must rely solely on the document's content, considering factors such as the document's date and the organs or tissues examined.

            Step 1: Identify the Earliest Relevant Report Date
            Locate the earliest report date that provides specific details about {self.registryItem1}, {self.registryItem2} and  {self.registryItem3} in relation to {self.cancerType}. This date will serve as the reference point for your analysis.

            Step 2: Verify Report Relevance
            Confirm that the document directly pertains to the diagnosis and characterization of {self.cancerType}. Focus on reports that explicitly address {self.registryItem1}, {self.registryItem2} and {self.registryItem3}, along with any related attributes.

            Step 3: Information Extraction
            Pathologic T
            Extract the pathologic T code, indicating primary tumor size or extent of invasion, using the following coding scheme:
            X: TX
            0: T0
            1A: T1a
            1B: T1b
            1C: T1c
            1M: T1mi/T1mic
            2A: T2a
            2B: T2b
            3: T3
            4: T4
            IS: Tis

            Pathologic N
            Extract the pathologic N code, reflecting regional lymph node involvement, using the following coding scheme:
            X: NX
            0: N0
            1: N1
            2: N2
            3: N3

            Pathologic M
            Extract the pathologic M code, representing distant metastasis, using the following coding scheme:
            1A: M1a
            1B: M1b
            1C: M1c
            B: pM (cannot be coded as X or 0, and should be coded as B)
            CC: M1c (metastases discovered intraoperatively or postoperatively without histological confirmation)

            Step 3.1: Additional Guidelines
            Pathologic T
            Pathologic T codes typically appear in the format T(pathologic T code)N(pathologic N code)[M(pathologic M code)], where the pathologic M code is optional. Extract and encode the pathologic T information using this format.
            If lung carcinoma cells are identified through sputum cytology but no tumor is detected in other examinations, code it as X (occult carcinoma).

            Pathologic N
            Pathologic N codes also follow the format T(pathologic T code)N(pathologic N code)[M(pathologic M code)], where the pathologic M code is optional. Extract and encode the pathologic N information accordingly.

            Pathologic M
            Pathologic M codes may or may not appear in the format T(pathologic T code)N(pathologic N code)[M(pathologic M code)]. If the format excludes the pathologic M code, default it to B.
            Unless microscopic evidence confirms cancer metastasis, pathologic M is coded as B.

            Step 4: Ensure Accuracy
            Your response must be a single, valid JSON object with the following structure:
            "explain": "[Provide a clear explanation based on the document]",
            "cite": "[Cite relevant passages]",
            "{self.registryItem1}": "[Extracted code for {self.registryItem1}]"
            "{self.registryItem2}": "[Extracted code for {self.registryItem2}]"
            "{self.registryItem3}": "[Extracted code for {self.registryItem3}]"

            The answer must be unique, with no multiple options or ambiguous results.
            If the correct {self.registryItem1}, {self.registryItem2} and  {self.registryItem3} cannot be determined due to insufficient or irrelevant information, respond with "NA".
            Do not include any additional outputs or explanations outside the JSON object.
            Your response must strictly follow the specified JSON format to ensure clarity and compliance with the task requirements.'''
            
        return systemPromptCOT