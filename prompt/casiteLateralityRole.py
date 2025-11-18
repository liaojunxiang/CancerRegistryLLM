class promptCasiteLateralityRole:
    def __init__(self,cancerType):
        self.cancerType = cancerType
        

    def getRole(self):
        if self.cancerType == 'lung':
            CasiteRole = """
                    C340: Main bronchus
                    C341: Upper lobe of the lung
                    C342: Middle lobe of the lung
                    C343: Lower lobe of the lung
                    C348: Overlapping lesion of the lung
                    C349: Lung, not otherwise specified (NOS)
            """
            return CasiteRole
        else:
            raise ValueError("Unsupported cancer type for CASITE Role")