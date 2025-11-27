class promptCasiteLateralityRole:
    def __init__(self,cancerType):
        self.cancerType = cancerType
        

    def getRole(self):
        if self.cancerType == 'bladder':
            CasiteRole = """
                    C670: Trigone of bladder
                    C671: Dome of bladder
                    C672: Lateral wall of bladder
                    C673: Anterior wall of bladder
                    C674: Posterior wall of bladder
                    C675: Bladder neck
                    C676: Bladder ureteric orifice
                    C677: Bladder urethral orifice
                    C678: Urachus
                    C679: Bladder, not otherwise specified (NOS)
            """
            return CasiteRole
        elif self.cancerType == 'breast':
            CasiteRole = """
                    C500: Nipple and areola
                    C501: Central portion of breast
                    C502: Upper-inner quadrant of breast
                    C503: Lower-inner quadrant of breast
                    C504: Upper-outer quadrant of breast
                    C505: Lower-outer quadrant of breast
                    C506: Axillary tail of breast
                    C508: Overlapping lesion of breast
                    C509: Breast, not otherwise specified (NOS)
            """
            return CasiteRole
        elif self.cancerType == 'cervical':
            CasiteRole = """
                    C530: Cervical canal
                    C531: Exocervix
                    C538: Overlapping lesion of cervix uteri
                    C539: Cervix uteri, not otherwise specified (NOS)
            """
            return CasiteRole
        elif self.cancerType == 'colorectal':
            CasiteRole = """
                    C180: Cecum
                    C181: Appendix
                    C182: Ascending colon
                    C183: Hepatic flexure of colon
                    C184: Transverse colon
                    C185: Splenic flexure of colon
                    C186: Descending colon
                    C187: Sigmoid colon
                    C188: Overlapping lesion of colon
                    C189: Colon, not otherwise specified (NOS)
                    C200: Rectosigmoid junction
                    C210: Rectum
            """
            return CasiteRole
        elif self.cancerType == 'esophageal':
            CasiteRole = """
                    C150: Cervical esophagus
                    C151: Thoracic esophagus
                    C152: Abdominal esophagus
                    C158: Overlapping lesion of esophagus
                    C159: Esophagus, not otherwise specified (NOS)
            """
            return CasiteRole
        elif self.cancerType == 'gastric':
            CasiteRole = """
                    C161: Cardia
                    C162: Fundus of stomach
                    C163: Body of stomach
                    C164: Pylorus
                    C165: Greater curvature of stomach
                    C166: Lesser curvature of stomach
                    C168: Overlapping lesion of stomach
                    C169: Stomach, not otherwise specified (NOS)
            """
            return CasiteRole
        elif self.cancerType == 'hematologic':
            CasiteRole = """
                    C420: Reticuloendothelial system
                    C421: Blood
                    C422: Bone marrow
                    C423: Spleen
                    C424: Lymph nodes
                    C425: Thymus
                    C426: Immunoproliferative disorders
            """
            return CasiteRole
        elif self.cancerType == 'laryngeal':
            CasiteRole = """
                    C320: Glottis
                    C321: Supraglottis
                    C322: Subglottis
                    C328: Overlapping lesion of larynx
                    C329: Larynx, not otherwise specified (NOS)
            """
            return CasiteRole
        elif self.cancerType == 'liver':
            CasiteRole = """
                    C220: Liver
                    C221: Intrahepatic bile duct
                    C222: Liver and intrahepatic bile duct
            """
            return CasiteRole
        elif self.cancerType == 'lung':
            CasiteRole = """
                    C340: Main bronchus
                    C341: Upper lobe of the lung
                    C342: Middle lobe of the lung
                    C343: Lower lobe of the lung
                    C348: Overlapping lesion of the lung
                    C349: Lung, not otherwise specified (NOS)
            """
            return CasiteRole
        elif self.cancerType == 'nasopharyngeal':
            CasiteRole = """
                    C110: Roof of nasopharynx
                    C111: Lateral wall of nasopharynx
                    C112: Posterior wall of nasopharynx
                    C113: Anterior wall of nasopharynx
                    C118: Overlapping lesion of nasopharynx
                    C119: Nasopharynx, not otherwise specified (NOS)
            """
            return CasiteRole
        elif self.cancerType == 'oral':
            CasiteRole = """
                    C020: Lip
                    C021: Tongue
                    C022: Floor of mouth
                    C023: Hard palate
                    C024: Alveolar ridge
                    C030: Buccal mucosa
                    C040: Retromolar area
                    C050: Hard palate and alveolar ridge
                    C060: Oropharynx
                    C080: Overlapping lesion of mouth
                    C090: Mouth, not otherwise specified (NOS)
            """
            return CasiteRole
        elif self.cancerType == 'ovarian':
            CasiteRole = """
                    C560: Ovary
                    C561: Fallopian tube
                    C562: Uterine adnexa
                    C569: Uterine adnexa, not otherwise specified (NOS)
            """
            return CasiteRole
        elif self.cancerType == 'prostate':
            CasiteRole = """
                    C619: Prostate gland
            """
            return CasiteRole
        elif self.cancerType == 'salivary_gland':
            CasiteRole = """
                    C070: Parotid gland
                    C071: Submandibular gland
                    C072: Sublingual gland
                    C073: Submaxillary gland
                    C080: Salivary gland
                    C089: Salivary gland, not otherwise specified (NOS)
            """
            return CasiteRole
        elif self.cancerType == 'uterus':
            CasiteRole = """
                    C540: Fundus of uterus
                    C541: Isthmus uteri
                    C542: Uterine corpus
                    C543: Uterine cornu
                    C548: Overlapping lesion of corpus uteri
                    C549: Corpus uteri, not otherwise specified (NOS)
            """
            return CasiteRole
        else:
            raise ValueError(f"Unsupported cancer type: {self.cancerType}")