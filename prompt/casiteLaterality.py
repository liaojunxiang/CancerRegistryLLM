from  prompt.casiteLateralityRole import promptCasiteLateralityRole

class promptCasiteLaterality:
    def __init__(self,cancerType):
        
        
        self.cancerType = cancerType + " cancer"
        self.registryItem1 = 'primary site'
        self.registryItem2 = 'laterality'
        self.anatomicalSystem = 'respiratory system (e.g., trachea, main bronchus, lung lobes)'
        
        self.role = promptCasiteLateralityRole(cancerType=cancerType)
        self.CASITE_Role = self.role.getRole()

    def getQuery(self):
        query = f'Retrieve the earliest clinical or pathological reports that document the diagnosis and characterization of primary {self.cancerType}, with a specific focus on the {self.registryItem1} and {self.registryItem2} within the {self.anatomicalSystem}. Prioritize documents that explicitly address the {self.registryItem1}, {self.registryItem2}, and the specific tissues or organs involved. The {self.registryItem1} refers to the exact region within the {self.anatomicalSystem} where the cancer originates, while {self.registryItem2} indicates whether the cancer is localized to one side or involves both sides of the paired organ.'
        return query

    def getSystemPrompt(self):
        system_prompt = f'''Your task is to accurately identify and confirm the {self.registryItem1} and {self.registryItem2} for diagnosing {self.cancer_type} based on the information provided in a clinical or pathological report. These items may pertain to specific regions or characteristics relevant to the {self.anatomicalSystem}. Your analysis must rely solely on the document's content, considering factors such as the document's date and the organs or tissues examined.

        Primary Site
        Determine the exact region within the respiratory system where the lung cancer is located by referencing the following codes:
        {self.CASITE_Role}

        For cases not classified as multiple primary tumors, if a single anatomical location includes both invasive and in situ lesions at different sub-sites, the primary site should be coded based on the invasive component.

        Laterality
        Identify the laterality using these codes:
        1: Right side
        2: Left side
        3: Unilateral, origin unclear
        4: Bilateral, origin unclear
        9: Unknown or not stated

        If the tumor is located on the right side, ensure the laterality is coded as 1. If located on the left side, code it as 2.
        If the laterality is unspecified but the tumor is confined to one side of a paired organ, code as 3.
        For lung cancer cases with bilateral tumor involvement and no definitive identification of the primary laterality, code as 4.

        Your response must be a single, valid JSON object with the following structure:
        "explain": "[Provide a clear explanation based on the document]",
        "cite": "[Cite relevant passages]",
        "{self.registryItem1}": "[Extracted code for {self.registryItem1}]"
        "{self.registryItem2}": "[Extracted code for {self.registryItem2}]"

        The answer must be unique, with no multiple options or ambiguous results.
        If the correct {self.registryItem1} and {self.registryItem2} cannot be determined due to insufficient or irrelevant information, respond with "NA".
        Do not include any additional outputs or explanations outside the JSON object.
        Your response must strictly follow the specified JSON format to ensure clarity and compliance with the task requirements.'''
        return system_prompt
    
    def getSystemPromptCOT(self):
        systemPromptCOT = f'''Your task is to accurately identify and confirm the {self.registryItem1} and {self.registryItem2} for diagnosing {self.cancerType} based on the information provided in a clinical or pathological report. These items may pertain to specific regions or characteristics relevant to the {self.anatomicalSystem}. Your analysis must rely solely on the document's content, considering factors such as the document's date and the organs or tissues examined.

            Step 1: Identify the Earliest Relevant Report Date
            Locate the earliest report date that provides specific details about {self.registryItem1} and {self.registryItem2} in relation to {self.cancerType}. This date will serve as the reference point for your analysis.

            Step 2: Verify Report Relevance
            Confirm that the document directly pertains to the diagnosis and characterization of {self.cancerType}. Focus on reports that explicitly address {self.registryItem1} and {self.registryItem2}, along with any related attributes.

            Step 3: Extract Information
            Determine the exact region within the respiratory system where the lung cancer is located by referencing the following codes:
            C340: Main bronchus
            C341: Upper lobe of the lung
            C342: Middle lobe of the lung
            C343: Lower lobe of the lung
            C348: Overlapping lesion of the lung
            C349: Lung, not otherwise specified (NOS)

            Identify the laterality using these codes:
            1: Right side
            2: Left side
            3: Unilateral, origin unclear
            4: Bilateral, origin unclear
            9: Unknown or not stated

            Step 3.1: Additional Instructions
            Primary Site:
            For cases not classified as multiple primary tumors, if a single anatomical location includes both invasive and in situ lesions at different sub-sites, the primary site should be coded based on the invasive component.

            Laterality:
            If the tumor is located on the right side, ensure the laterality is coded as 1. If located on the left side, code it as 2.
            If the laterality is unspecified but the tumor is confined to one side of a paired organ, code as 3.
            For lung cancer cases with bilateral tumor involvement and no definitive identification of the primary laterality, code as 4.

            Step 4: Ensure Accuracy
            Your response must be a single, valid JSON object with the following structure:
            "explain": "[Provide a clear explanation based on the document]",
            "cite": "[Cite relevant passages]",
            "{self.registryItem1}": "[Extracted code for {self.registryItem1}]"
            "{self.registryItem2}": "[Extracted code for {self.registryItem2}]"

            The answer must be unique, with no multiple options or ambiguous results.
            If the correct {self.registryItem1} and {self.registryItem2} cannot be determined due to insufficient or irrelevant information, respond with "NA".
            Do not include any additional outputs or explanations outside the JSON object.
            Your response must strictly follow the specified JSON format to ensure clarity and compliance with the task requirements.
            '''
        return systemPromptCOT
    
