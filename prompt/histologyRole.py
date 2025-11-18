class promptHistologyRole:
    def __init__(self,cancerType):
        self.cancerType = cancerType
        

    def getRole(self):
        if self.cancerType == 'lung':
            HistologyRole = """
                8010: Use this code if the histology type is "Carcinoma, NOS" or "Carcinoma in situ, NOS".
                8012: Use this code if the histology type is "Large cell carcinoma" or "Large cell carcinoma, NOS".
                8013: Use this code if the histology type is "Large cell neuroendocrine carcinoma" or "Combined large cell neuroendocrine carcinoma".
                8022: Use this code if the histology type is "Pleomorphic carcinoma".
                8041: Use this code if the histology type is "Small cell carcinoma", "Small cell carcinoma, NOS" or "Small cell neuroendocrine carcinoma".
                8046: Use this code if the histology type is "Non-small cell carcinoma".
                8070: Use this code if the histology type is "Squamous cell carcinoma", "Squamous cell carcinoma in situ, NOS" or "Squamous cell carcinoma, NOS".
                8071: Use this code if the histology type is "Keratinizing squamous cell carcinoma" or "Squamous cell carcinoma, keratinizing, NOS".
                8072: Use this code if the histology type is "Non-keratinizing carcinoma" or "Squamous cell carcinoma, large cell, nonkeratinizing".
                8140: Use this code if the histology type is "Adenocarcinoma", "Adenocarcinoma invasive", "Adenocarcinoma in situ" or "Adenocarcinoma, NOS".
                8144: Use this code if the histology type is "Enteric adenocarcinoma" or "pulmonary intestinal-type adenocarcinoma" (This code is commonly associated with the histologic description "intestinal type adenocarcinoma". However, in the context of lung cancer, it is classified as "enteric adenocarcinoma").
                8230: Use this code if the histology type is "Solid adenocarcinoma", "Adenocarcinoma, solid predominant", "Duct carcinoma in situ, solid type" or "Solid carcinoma, NOS".
                8240: Use this code if the histology type is "Typical carcinoid" or "Carcinoid tumor, malignant".
                8246: Use this code if the histology type is "Neuroendocrine carcinoma".
                8249: Use this code if the histology type is "Atypical carcinoid" or "Neuroendocrine tumor".
                8250: Use this code if the histology type is "Adenocarcinoma, lepidic predominant", "Non-mucinous adenocarcinoma in situ", "Non-mucinous adenocarcinoma preinvasive", "Adenocarcinoma in situ, non-mucinous" or "Lepidic adenocarcinoma".
                8253: Use this code if the histology type is "Mucinous carcinoma", "Mucinous adenocarcinoma preinvasive", "Mucinous adenocarcinoma in situ", "Adenocarcinoma in situ, mucinous" or "Invasive mucinous adenocarcinoma".
                8255: Use this code if the histology type is "Adenocarcinoma with mixed subtypes".
                8256: Use this code if the histology type is "Minimally invasive adenocarcinoma, non-mucinous", "Non-mucinous adenocarcinoma microinvasive", "Non-mucinous adenocarcinoma minimally invasive" or "Minimally invasive adenocarcinoma".
                8260: Use this code if the histology type is "Adenocarcinoma, papillary predominant", "Papillary adenocarcinoma" or "Papillary adenocarcinoma, NOS".
                8265: Use this code if the histology type is "Micropapillary adenocarcinoma", "Adenocarcinoma, micropapillary predominant" or "Micropapillary carcinoma, NOS".
                8430: Use this code if the histology type is "Mucoepidermoid carcinoma".
                8551: Use this code if the histology type is "Acinar cell cystadenocarcinoma", "Acinar adenocarcinoma" or "Adenocarcinoma, acinar predominant".
                8560: Use this code if the histology type is "Adenosquamous carcinoma".
                8574: Use this code if the histology type is "Adenocarcinoma with neuroendocrine differentiation".
                8714: Use this code if the histology type is "PEComa, malignant".
                8980: Use this code if the histology type is "Carcinosarcoma, NOS".
            """
        elif  self.cancerType == 'breast':
            HistologyRole = """
                8010: Use this code if the histology type is ""Carcinoma, NOS"".
                8211: Use this code if the histology type is  ""Tubular adenocarcinoma"" or ""Tubular carcinoma"".
                8249: Use this code if the histology type is ""Atypical carcinoid tumor "" or ""Neuroendocrine carcinoma, moderately differentiated""  or ""Neuroendocrine tumor, grade 2"".
                8401: Use this code if the histology type is ""Apocrine adenocarcinoma"" or ""Apocrine carcinoma"".
                8480: Use this code if the histology type is ""Mucinous adenocarcinoma"" or ""Acinar adenocarcinoma, mucinous variant"" or ""Colloid adenocarcinoma"" or ""Colloid carcinoma"" or ""Gelatinous adenocarcinoma"" or ""Gelatinous carcinoma"" or ""Mucinous carcinoma"" or ""Mucoid adenocarcinoma"" or  ""Mucoid carcinoma""  or ""Mucous adenocarcinoma"" or ""Mucous carcinoma"" or ""Pseudomyxoma peritonei with unknown primary site"" or ""Mucinous tubular and spindle cell carcinoma"". 
                8500: Use this code if the histology type is ""Infiltrating duct carcinoma, NOS"" or ""Invasive breast carcinoma of no special type"" or ""Duct adenocarcinoma, NOS"" or ""Duct carcinoma, NOS"" or ""Ductal carcinoma, NOS"" or ""Duct cell carcinoma"" or ""Infiltrating duct adenocarcinoma"" or ""Basal like carcinoma of breast"" or ""Adenocarcinoma of mammary gland type"" or ""Adenocarcinoma of anogenital mammary-like glands"" or ""Carcinoma of the male breast"".
                8503: Use this code if the histology type is ""Noninfiltrating intraductal papillary adenocarcinoma"" or ""Intraductal papillary adenocarcinoma, NOS"" or ""DCIS, papillary"" or ""Ductal carcinoma in situ, papillary"" or ""Noninfiltrating intraductal papillary carcinoma"" or ""Intraductal papilloma with DCIS"" or ""Intraductal papillary neoplasm with high grade intraepithelial neoplasia"" or ""Intracystic papillary neoplasm with high grade intraepithelial neoplasia"" or ""Intracystic papillary tumor with high grade dysplasia"" or ""Intracystic papillary tumor with high grade intraepithelial neoplasia"" or ""Intraductal papillary neoplasm with high grade dysplasia"" or ""Intraductal papillary tumor with high grade dysplasia"" or ""Intraductal papillary tumor with high grade intraepithelial neoplasia"" or ""Intraductal tubular-papillary neoplasm, high grade"" or ""Intraductal papillary adenocarcinoma with invasion"" or ""Infiltrating papillary adenocarcinoma"" or ""Infiltrating and papillary adenocarcinoma"" or ""Papillary carcinoma of the breast"" or ""Intraductal papillary neoplasm with associated invasive carcinoma"" or ""Intracystic papillary neoplasm with associated invasive carcinoma"".
                8504: Use this code if the histology type is ""Encapsulated papillary carcinoma"" or ""Noninfiltrating intracystic carcinoma"" or ""Encysted papillary carcinoma"" or ""Intracystic papillary carcinoma"" or ""Intracystic carcinoma, NOS"" or ""Intracystic papillary adenocarcinoma"" or ""Encapsulated papillary carcinoma with invasion"" or ""Encysted papillary carcinoma with invasion"" or ""Intracystic papillary carcinoma with invasion"".
                8507: Use this code if the histology type is ""Intraductal micropapillary carcinoma"" or ""Ductal carcinoma in situ, micropapillary"" or ""Intraductal carcinoma,  clinging, high grade"" or ""Invasive micropapillary carcinoma of breast"" or ""Micropapillary carcinoma of breast"".
                8509: Use this code if the histology type is ""Solid papillary carcinoma in situ"" or ""Endocrine mucin-producing sweat gland carcinoma in situ"" or ""Solid papillary carcinoma with invasion"" or ""Endocrine mucin-producing sweat gland carcinoma"".
                8520: Use this code if the histology type is ""Lobular carcinoma in situ, NOS"" or ""LCIS, NOS"" or ""Lobular carcinoma, noninfiltrating"" or ""Lobular carcinoma in situ, classic"" or ""Intraductal papilloma with lobular carcinoma in situ"" or ""Lobular carcinoma, NOS"" or ""Infiltrating lobular carcinoma, NOS"" or ""Lobular adenocarcinoma"".
                8522: Use this code if the histology type is ""Intraductal carcinoma and lobular carcinoma in situ"" or ""Infiltrating duct and lobular carcinoma"" or ""Lobular and ductal carcinoma"" or ""Intraductal and lobular carcinoma"" or ""Infiltrating duct and lobular carcinoma in situ"" or ""Infiltrating lobular carcinoma and ductal carcinoma in situ"".
                8540: Use this code if the histology type is ""Paget disease, mammary"" or ""Paget disease of breast"".
                8541: Use this code if the histology type is ""Paget disease and infiltrating duct carcinoma of breast"".
                8543: Use this code if the histology type is ""Paget disease and intraductal carcinoma of breast"".
                8574: Use this code if the histology type is ""Adenocarcinoma with neuroendocrine differentiation"" or ""Carcinoma with neuroendocrine differentiation"" or ""Adenocarcinoma admixed with neuroendocrine carcinoma"".
                9020: Use this code if the histology type is ""Phyllodes tumor, malignant"" or ""Cystosarcoma phyllodes, malignant"" or ""Periductal stromal tumor, low grade"".
            """
        elif  self.cancerType == 'oral':
            HistologyRole = """
                8051: Use this code if the histology type is "Verrucous carcinoma, NOS" or "Verrucous epidermoid carcinoma" or "Verrucous squamous cell carcinoma".
                8070: Use this code if the histology type is "Squamous cell carcinoma, NOS" or "Squamous cell carcinoma, usual type" or "Epidermoid carcinoma, NOS" or "Squamous carcinoma".
                8071: Use this code if the histology type is "Differentiated intraepithelial neoplasia" or "Differentiated penile intraepithelial neoplasia (PeIN)" or "Differentiated vulva intraepithelial neoplasia (VIN)" or "Squamous cell carcinoma, keratinizing, NOS" or "Epidermoid carcinoma, keratinizing" or "Squamous cell carcinoma, large cell, keratinizing" or "Keratoacanthoma".
                8074: Use this code if the histology type is "Squamous cell carcinoma, spindle cell" or "Epidermoid carcinoma, spindle cell" or "Squamous cell carcinoma, sarcomatoid" or "Pseudovascular squamous cell carcinoma". 
                8077: Use this code if the histology type is "Squamous intraepithelial neoplasia, high grade" or "Squamous intraepithelial neoplasia, grade III" or "Squamous dysplasia, high grade" or "High grade intra-epithelial lesion" or "Anal intraepithelial neoplasia, grade III" or "AIN III" or "Cervical intraepithelial neoplasia, grade III" or "CIN III, NOS" or "CIN III with severe dysplasia" or "Esophageal squamous intraepithelial neoplasia (dysplasia), high grade" or "Vaginal intraepithelial neoplasia, grade III" or "VAIN III" or "Vulvar intraepithelial neoplasia, grade III" or "VIN III". 
                8310: Use this code if the histology type is "Clear cell adenocarcinoma, NOS" or "Clear cell carcinoma" or "Clear cell adenocarcinoma, mesonephroid" or "Clear cell renal cell carcinoma". 
                8430: Use this code if the histology type is "Mucoepidermoid carcinoma".
                8480: Use this code if the histology type is "Mucinous adenocarcinoma" or "Acinar adenocarcinoma, mucinous variant" or "Colloid adenocarcinoma" or "Colloid carcinoma" or "Gelatinous adenocarcinoma" or "Gelatinous carcinoma" or "Mucinous carcinoma" or "Mucoid adenocarcinoma" or "Mucoid carcinoma" or "Mucous adenocarcinoma" or "Mucous carcinoma" or "Pseudomyxoma peritonei with unknown primary site" or "Mucinous tubular and spindle cell carcinoma".
                8982: Use this code if the histology type is "Malignant myoepithelioma" or "Myoepithelial carcinoma" or "Myoepithelioma, infiltrating".
            """
        elif  self.cancerType == 'liver':
            HistologyRole = """
                8010: Use this code if the histology type is "Carcinoma in situ, NOS" or "Intraepithelial carcinoma, NOS" or "Carcinoma, NOS" or "Epithelial tumor, malignant" or "Heterotopia-associated carcinoma".
                8020: Use this code if the histology type is "Carcinoma, undifferentiated, NOS" or "Carcinoma, poorly differentiated, NOS" or "Anaplastic undifferentiated carcinoma" or "Dedifferentiated carcinoma".
                8030: Use this code if the histology type is "Giant cell and spindle cell carcinoma".
                8033: Use this code if the histology type is "Pseudosarcomatous carcinoma" or "Sarcomatoid carcinoma".
                8140: Use this code if the histology type is "Adenocarcinoma in situ, NOS" or "Adenocarcinoma, NOS" or "Adenocarcinoma, usual type" or "Carcinoma of Skene, Cowper and Littre Glands" or "Endolymphatic sac tumor" or "Parathyroid carcinoma" or "Acinar adenocarcinoma of prostate".
                8160: Use this code if the histology type is "Cholangiocarcinoma" or "Bile duct adenocarcinoma" or "Bile duct carcinoma".
                8170: Use this code if the histology type is "Hepatocellular carcinoma, NOS" or "Hepatoma, NOS" or "Hepatocarcinoma" or "Hepatoma, malignant" or "Liver cell carcinoma".
                8180: Use this code if the histology type is "Combined hepatocellular carcinoma and cholangiocarcinoma" or "Hepatocholangiocarcinoma" or "Mixed hepatocellular and bile duct carcinoma".
                8503: Use this code if the histology type is "Noninfiltrating intraductal papillary adenocarcinoma" or "Intraductal papillary adenocarcinoma, NOS" or "Intraductal papillary carcinoma, NOS" or "DCIS, papillary" or "Ductal carcinoma in situ, papillary" or "Noninfiltrating intraductal papillary carcinoma" or "Intraductal papilloma with DCIS" or "Intraductal papillary neoplasm with high grade intraepithelial neoplasia" or "Intracystic papillary neoplasm with high grade intraepithelial neoplasia" or "Intracystic papillary tumor with high grade dysplasia" or "Intracystic papillary tumor with high grade intraepithelial neoplasia" or "Intraductal papillary neoplasm with high grade dysplasia" or "Intraductal papillary tumor with high grade dysplasia" or "Intraductal papillary tumor with high grade intraepithelial neoplasia" or "Intraductal tubular-papillary neoplasm, high grade" or "Intraductal papillary adenocarcinoma with invasion" or "Infiltrating papillary adenocarcinoma" or "Infiltrating and papillary adenocarcinoma" or "Papillary carcinoma of the breast" or "Intraductal papillary neoplasm with associated invasive carcinoma" or "Intracystic papillary neoplasm with associated invasive carcinoma".
                9120: Use this code if the histology type is "Hemangiosarcoma" or "Angiosarcoma".
                9133: Use this code if the histology type is "Epithelioid hemangioendothelioma, NOS" or "Epithelioid hemangioendothelioma, malignant" or "Intravascular bronchial alveolar tumor".
            """
        elif  self.cancerType == 'colorectal':
            HistologyRole = """
                8010: Use this code if the histology type is "Carcinoma, NOS".
                8033: Use this code if the histology type is "Epithelioid hemangioendothelioma, NOS" or "Epithelioid hemangioendothelioma, malignant" or "Intravascular bronchial alveolar tumor".
                8070: Use this code if the histology type is "Squamous cell carcinoma, NOS", "Squamous cell carcinoma in situ" or "Squamous cell carcinoma".
                8140: Use this code if the histology type is "Adenocarcinoma in situ, NOS" or "Adenocarcinoma, NOS" or "Adenocarcinoma, usual type" or "Carcinoma of Skene, Cowper and Littre Glands" or "Endolymphatic sac tumor" or "Parathyroid carcinoma" or "Acinar adenocarcinoma of prostate".
                8152: Use this code if the histology type is "Glucagonoma, NOS" or "Alpha cell tumor, NOS" or "Enteroglucagonoma, NOS" or "Glucagon-like peptide-producing tumor" or "L-cell tumor" or "Pancreatic peptide and pancreatic peptide-like peptide within terminal tyrosine amide producing tumor" or "PP/PYY producing tumor".
                8211: Use this code if the histology type is  "Tubular adenocarcinoma" or "Tubular carcinoma".
                8240: Use this code if the histology type is "Carcinoid tumor, NOS" or "Carcinoid, NOS" or "Bronchial adenoma, carcinoid" or "Neuroendocrine carcinoma, low grade" or "Neuroendocrine carcinoma, well-differentiated" or "Neuroendocrine tumor, grade I" or "Typical carcinoid".
                8244: Use this code if the histology type is "Mixed adenoneuroendocrine carcinoma" or "Combined carcinoid and adenocarcinoma" or "Combined/mixed carcinoid and adenocarcinoma" or "Composite carcinoid" or "MANEC" or "Mixed carcinoid-adenocarcinoma".
                8249: Use this code if the histology type is "Atypical carcinoid tumor " or "Neuroendocrine carcinoma, moderately differentiated"  or "Neuroendocrine tumor, grade 2".
                8261: Use this code if the histology type is "Adenocarcinoma in situ in villous adenoma" or "Adenocarcinoma in villous adenoma".
                8263: Use this code if the histology type is "Adenocarcinoma in situ in tubulovillous adenoma" or "Adenocarcinoma in tubulovillous adenoma" or "Villoglandular carcinoma" or "Villoglandular variant of endometrioid adenocarcinoma" or "Papillotubular adenocarcinoma" or "Tubulopapillary adenocarcinoma".
                8480: Use this code if the histology type is "Mucinous adenocarcinoma" or "Acinar adenocarcinoma, mucinous variant" or "Colloid adenocarcinoma" or "Colloid carcinoma" or "Gelatinous adenocarcinoma" or "Gelatinous carcinoma" or "Mucinous carcinoma" or "Mucoid adenocarcinoma" or  "Mucoid carcinoma"  or "Mucous adenocarcinoma" or "Mucous carcinoma" or "Pseudomyxoma peritonei with unknown primary site" or "Mucinous tubular and spindle cell carcinoma".
                8490: Use this code if the histology type is "Signet ring cell carcinoma" or "Signet ring cell adenocarcinoma" or "Acinar adenocarcinoma, signet ring-like variant" or "Mucinous carcinoma, signet ring cell type" or "Poorly cohesive carcinoma" or "Signet ring cell/histiocytoid carcinoma". 
                8720: Use this code if the histology type is "Melanoma in situ" or "Malignant melanoma, NOS" or "Melanoma, NOS" or "Nevoid melanoma".
                8936: Use this code if the histology type is "Gastrointestinal stromal sarcoma" or "Gastrointestinal stromal tumor, malignant" or "GIST, malignant".
            """
        elif  self.cancerType == 'uterus':
            HistologyRole = """
                8020: Use this code if the histology type is "Carcinoma, undifferentiated, NOS" or "Carcinoma, poorly differentiated, NOS" or "Anaplastic undifferentiated carcinoma" or "Dedifferentiated carcinoma".
                8041: Use this code if the histology type is "Small cell carcinoma, NOS" or "Reserve cell carcinoma" or "Round cell carcinoma" or "Small cell neuroendocrine carcinoma" or "Small cell carcinoma, pulmonary type".
                8140: Use this code if the histology type is "Adenocarcinoma in situ, NOS" or "Adenocarcinoma, NOS" or "Adenocarcinoma, usual type" or "Carcinoma of Skene, Cowper and Littre Glands" or "Endolymphatic sac tumor" or "Parathyroid carcinoma" or "Acinar adenocarcinoma of prostate".
                8249: Use this code if the histology type is "Atypical carcinoid tumor" or "Neuroendocrine carcinoma, moderately differentiated" or "Neuroendocrine tumor, grade 2".
                8310: Use this code if the histology type is "Clear cell adenocarcinoma, NOS" or "Clear cell carcinoma" or "Clear cell adenocarcinoma, mesonephroid" or "Clear cell renal cell carcinoma".
                8323: Use this code if the histology type is "Mixed cell adenocarcinoma".
                8380: Use this code if the histology type is "Endometrioid intraepithelial neoplasia" or "Atypical hyperplasia of the endometrium" or "Endometrioid adenocarcinoma, NOS" or "Endometrioid carcinoma, NOS" or "Endometrioid cystadenocarcinoma".
                8441: Use this code if the histology type is "Serous intraepithelial carcinoma" or "Serous tubal intraepithelial carcinoma (STIC)" or "Serous endometrial intraepithelial carcinoma" or "Serous cystadenocarcinoma, NOS" or "Serous adenocarcinoma, NOS" or "Serous carcinoma, NOS" or "Serous papillary adenocarcinoma, NOS".
                8805: Use this code if the histology type is "Undifferentiated sarcoma" or "Desmoplastic small round cell tumor".
                8890: Use this code if the histology type is "Leiomyosarcoma, NOS".
                8900: Use this code if the histology type is "Rhabdomyosarcoma, NOS" or "Rhabdosarcoma".
                8896: Use this code if the histology type is "Myxoid leiomyosarcoma".
                8930: Use this code if the histology type is "Endometrial stromal sarcoma, NOS" or "Endometrial sarcoma, NOS" or "Endometrial stromal sarcoma, high grade" or "Endometrioid stromal sarcoma, high grade".
                8935: Use this code if the histology type is "Stromal sarcoma, NOS".
                8980: Use this code if the histology type is "Carcinosarcoma, NOS".
                9110: Use this code if the histology type is "Mesonephroma, malignant" or "Mesonephroma, NOS" or "Mesonephric adenocarcinoma" or "Wolffian duct carcinoma" or "Adenocarcinoma of rete ovarii".
            """
        elif  self.cancerType == 'prostate':
            HistologyRole = """
                8010: Use this code if the histology type is "Carcinoma, NOS".
                8033: Use this code if the histology type is "Epithelioid hemangioendothelioma, NOS" or "Epithelioid hemangioendothelioma, malignant" or "Intravascular bronchial alveolar tumor".
                8070: Use this code if the histology type is "Squamous cell carcinoma, NOS", "Squamous cell carcinoma in situ" or "Squamous cell carcinoma".
                8140: Use this code if the histology type is "Adenocarcinoma in situ, NOS" or "Adenocarcinoma, NOS" or "Adenocarcinoma, usual type" or "Carcinoma of Skene, Cowper and Littre Glands" or "Endolymphatic sac tumor" or "Parathyroid carcinoma" or "Acinar adenocarcinoma of prostate".
                8152: Use this code if the histology type is "Glucagonoma, NOS" or "Alpha cell tumor, NOS" or "Enteroglucagonoma, NOS" or "Glucagon-like peptide-producing tumor" or "L-cell tumor" or "Pancreatic peptide and pancreatic peptide-like peptide within terminal tyrosine amide producing tumor" or "PP/PYY producing tumor".
                8211: Use this code if the histology type is  "Tubular adenocarcinoma" or "Tubular carcinoma".
                8240: Use this code if the histology type is "Carcinoid tumor, NOS" or "Carcinoid, NOS" or "Bronchial adenoma, carcinoid" or "Neuroendocrine carcinoma, low grade" or "Neuroendocrine carcinoma, well-differentiated" or "Neuroendocrine tumor, grade I" or "Typical carcinoid".
                8244: Use this code if the histology type is "Mixed adenoneuroendocrine carcinoma" or "Combined carcinoid and adenocarcinoma" or "Combined/mixed carcinoid and adenocarcinoma" or "Composite carcinoid" or "MANEC" or "Mixed carcinoid-adenocarcinoma".
                8249: Use this code if the histology type is "Atypical carcinoid tumor " or "Neuroendocrine carcinoma, moderately differentiated"  or "Neuroendocrine tumor, grade 2".
                8261: Use this code if the histology type is "Adenocarcinoma in situ in villous adenoma" or "Adenocarcinoma in villous adenoma".
                8263: Use this code if the histology type is "Adenocarcinoma in situ in tubulovillous adenoma" or "Adenocarcinoma in tubulovillous adenoma" or "Villoglandular carcinoma" or "Villoglandular variant of endometrioid adenocarcinoma" or "Papillotubular adenocarcinoma" or "Tubulopapillary adenocarcinoma".
                8480: Use this code if the histology type is "Mucinous adenocarcinoma" or "Acinar adenocarcinoma, mucinous variant" or "Colloid adenocarcinoma" or "Colloid carcinoma" or "Gelatinous adenocarcinoma" or "Gelatinous carcinoma" or "Mucinous carcinoma" or "Mucoid adenocarcinoma" or  "Mucoid carcinoma"  or "Mucous adenocarcinoma" or "Mucous carcinoma" or "Pseudomyxoma peritonei with unknown primary site" or "Mucinous tubular and spindle cell carcinoma".
                8490: Use this code if the histology type is "Signet ring cell carcinoma" or "Signet ring cell adenocarcinoma" or "Acinar adenocarcinoma, signet ring-like variant" or "Mucinous carcinoma, signet ring cell type" or "Poorly cohesive carcinoma" or "Signet ring cell/histiocytoid carcinoma". 
                8720: Use this code if the histology type is "Melanoma in situ" or "Malignant melanoma, NOS" or "Melanoma, NOS" or "Nevoid melanoma".
                8936: Use this code if the histology type is "Gastrointestinal stromal sarcoma" or "Gastrointestinal stromal tumor, malignant" or "GIST, malignant".
            """
        elif  self.cancerType == 'esophageal':
            HistologyRole = """
                8041: Use this code if the histology type is "Small cell carcinoma, NOS" or "Reserve cell carcinoma" or "Round cell carcinoma" or "Small cell neuroendocrine carcinoma" or "Small cell carcinoma, pulmonary type".
                8070: Use this code if the histology type is "Squamous cell carcinoma in situ, NOS" or "Epidermoid carcinoma in situ, NOS" or "Intraepidermal carcinoma, NOS" or "Intraepithelial squamous cell carcinoma".
                8077: Use this code if the histology type is "Squamous intraepithelial neoplasia, high grade" or "Squamous intraepithelial neoplasia, grade III" or "Squamous dysplasia, high grade" or "High grade intra-epithelial lesion" or "Anal intraepithelial neoplasia, grade III" or "AIN III" or "Cervical intraepithelial neoplasia, grade III" or "CIN III, NOS" or "CIN III with severe dysplasia" or "Esophageal squamous intraepithelial neoplasia (dysplasia), high grade" or "Vaginal intraepithelial neoplasia, grade III" or "VAIN III" or "Vulvar intraepithelial neoplasia, grade III" or "VIN III".
                8140: Use this code if the histology type is "Adenocarcinoma in situ, NOS" or "Adenocarcinoma, NOS" or "Adenocarcinoma, usual type" or "Carcinoma of Skene, Cowper and Littre Glands" or "Endolymphatic sac tumor" or "Parathyroid carcinoma" or "Acinar adenocarcinoma of prostate".
                8560: Use this code if the histology type is "Adenosquamous carcinoma" or "Mixed adenocarcinoma and epidermoid carcinoma" or "Mixed adenocarcinoma and squamous cell carcinoma" or "Squamoid eccrine ductal carcinoma".
                8936: Use this code if the histology type is "Gastrointestinal stromal sarcoma" or "Gastrointestinal stromal tumor, malignant" or "GIST, malignant".
            """    
        elif  self.cancerType == 'gastric':
            HistologyRole = """
                8010: Use this code if the histology type is "Carcinoma in situ, NOS" or "Intraepithelial carcinoma, NOS" or "Carcinoma, NOS" or "Epithelial tumor, malignant" or "Heterotopia-associated carcinoma".
                8020: Use this code if the histology type is "Carcinoma, undifferentiated, NOS" or "Carcinoma, poorly differentiated, NOS" or "Anaplastic undifferentiated carcinoma" or "Dedifferentiated carcinoma".
                8140: Use this code if the histology type is "Adenocarcinoma in situ, NOS" or "Adenocarcinoma, NOS" or "Adenocarcinoma, usual type" or "Carcinoma of Skene, Cowper and Littre Glands" or "Endolymphatic sac tumor" or "Parathyroid carcinoma" or "Acinar adenocarcinoma of prostate".
                8144: Use this code if the histology type is "Adenocarcinoma, intestinal type" or "Adenocarcinoma, enteric" or "Carcinoma, intestinal type".
                8148: Use this code if the histology type is "Glandular intraepithelial neoplasia, high grade" or "Glandular intraepithelial neoplasia, grade III" or "Flat intraepithelial neoplasia, high grade" or "Biliary intraepithelial neoplasia, high grade" or "Biliary intraepithelial neoplasia, grade 3 (BilIN-3)" or "Esophageal glandular dysplasia (intraepithelial neoplasia), high grade" or "Esophageal intraepithelial neoplasia, high grade" or "Flat intraepithelial glandular neoplasia, high grade" or "Flat intraepithelial neoplasia (dysplasia), high grade" or "Prostatic intraepithelial neoplasia, grade III" or "PIN III" or "Prostatic intraepithelial neoplasia, high grade".
                8211: Use this code if the histology type is "Tubular adenocarcinoma" or "Tubular carcinoma".
                8244: Use this code if the histology type is "Mixed adenoneuroendocrine carcinoma" or "Combined carcinoid and adenocarcinoma" or "Combined/mixed carcinoid and adenocarcinoma" or "Composite carcinoid" or "MANEC" or "Mixed carcinoid-adenocarcinoma".
                8246: Use this code if the histology type is "Neuroendocrine carcinoma, NOS" or "Poorly differentiated neuroendocrine neoplasm".
                8490: Use this code if the histology type is "Signet ring cell carcinoma" or "Signet ring cell adenocarcinoma" or "Acinar adenocarcinoma, signet ring-like variant" or "Mucinous carcinoma, signet ring cell type" or "Poorly cohesive carcinoma" or "Signet ring cell/histiocytoid carcinoma".
                8500: Use this code if the histology type is "Intraductal carcinoma, noninfiltrating, NOS" or "Intraductal adenocarcinoma, noninfiltrating, NOS" or "Intraductal carcinoma, NOS" or "Ductal carcinoma in situ, NOS" or "DCIS, NOS" or "DIN 3" or "Ductal intraepithelial neoplasia 3" or "Cystic hypersecretory carcinoma" or "Cystic hypersecretory carcinoma, intraductal".
                8936: Use this code if the histology type is "Gastrointestinal stromal sarcoma" or "Gastrointestinal stromal tumor, malignant" or "GIST, malignant".
            """
        elif  self.cancerType == 'cervical':
            HistologyRole = """
                8000: Use this code if the histology type is "Neoplasm, malignant" or "Blastoma, NOS" or "Tumor, malignant, NOS" or "Cancer" or "Malignancy" or "Unclassified tumor, malignant".
                8010: Use this code if the histology type is "Carcinoma in situ, NOS" or "Intraepithelial carcinoma, NOS" or "Carcinoma, NOS" or "Epithelial tumor, malignant" or "Heterotopia-associated carcinoma".
                8020: Use this code if the histology type is "Carcinoma, undifferentiated, NOS" or "Carcinoma, poorly differentiated, NOS" or "Anaplastic undifferentiated carcinoma" or "Dedifferentiated carcinoma".
                8041: Use this code if the histology type is "Small cell carcinoma, NOS" or "Reserve cell carcinoma" or "Round cell carcinoma" or "Small cell neuroendocrine carcinoma" or "Small cell carcinoma, pulmonary type".
                8045: Use this code if the histology type is "Combined small cell carcinoma" or "Mixed small cell carcinoma" or "Combined small cell-adenocarcinoma" or "Combined small cell-large cell carcinoma" or "Combined small cell-squamous cell carcinoma".
                8070: Use this code if the histology type is "Squamous cell carcinoma in situ, NOS" or "Epidermoid carcinoma in situ, NOS" or "Intraepidermal carcinoma, NOS" or "Intraepithelial squamous cell carcinoma".
                8071: Use this code if the histology type is "Differentiated intraepithelial neoplasia" or "Differentiated penile intraepithelial neoplasia (PeIN)" or "Differentiated vulva intraepithelial neoplasia (VIN)".
                8072: Use this code if the histology type is "Squamous cell carcinoma, large cell, nonkeratinizing, NOS" or "Epidermoid carcinoma, large cell, nonkeratinizing" or "Squamous cell carcinoma, nonkeratinizing, NOS".
                8077: Use this code if the histology type is "Squamous intraepithelial neoplasia, high grade" or "Squamous intraepithelial neoplasia, grade III" or "Squamous dysplasia, high grade" or "High grade intra-epithelial lesion" or "Anal intraepithelial neoplasia, grade III" or "AIN III" or "Cervical intraepithelial neoplasia, grade III" or "CIN III, NOS" or "CIN III with severe dysplasia" or "Esophageal squamous intraepithelial neoplasia (dysplasia), high grade" or "Vaginal intraepithelial neoplasia, grade III" or "VAIN III" or "Vulvar intraepithelial neoplasia, grade III" or "VIN III".
                8085: Use this code if the histology type is "Squamous cell carcinoma, HPV-positive".
                8140: Use this code if the histology type is "Adenocarcinoma in situ, NOS" or "Adenocarcinoma, NOS" or "Adenocarcinoma, usual type" or "Carcinoma of Skene, Cowper and Littre Glands" or "Endolymphatic sac tumor" or "Parathyroid carcinoma" or "Acinar adenocarcinoma of prostate".
                8482: Use this code if the histology type is "Mucinous adenocarcinoma, endocervical type" or "Mucinous adenocarcinoma, endocervical, gastric type".
                8560: Use this code if the histology type is "Adenosquamous carcinoma" or "Mixed adenocarcinoma and epidermoid carcinoma" or "Mixed adenocarcinoma and squamous cell carcinoma" or "Squamoid eccrine ductal carcinoma".
            """    
        elif  self.cancerType == 'ovarian':
            HistologyRole = """
                8010: Use this code if the histology type is "Carcinoma in situ, NOS" or "Intraepithelial carcinoma, NOS" or "Carcinoma, NOS" or "Epithelial tumor, malignant" or "Heterotopia-associated carcinoma".
                8041: Use this code if the histology type is "Small cell carcinoma, NOS" or "Reserve cell carcinoma" or "Round cell carcinoma" or "Small cell neuroendocrine carcinoma" or "Small cell carcinoma, pulmonary type".
                8070: Use this code if the histology type is "Squamous cell carcinoma in situ, NOS" or "Epidermoid carcinoma in situ, NOS" or "Intraepidermal carcinoma, NOS" or "Intraepithelial squamous cell carcinoma" or "Squamous cell carcinoma, NOS" or "Squamous cell carcinoma, usual type" or "Epidermoid carcinoma, NOS" or "Squamous carcinoma" or "Squamous cell epithelioma".
                8310: Use this code if the histology type is "Clear cell adenocarcinoma, NOS" or "Clear cell carcinoma" or "Clear cell adenocarcinoma, mesonephroid" or "Clear cell renal cell carcinoma".
                8380: Use this code if the histology type is "Endometrioid intraepithelial neoplasia" or "Atypical hyperplasia of the endometrium" or "Endometrioid adenocarcinoma, NOS" or "Endometrioid carcinoma, NOS" or "Endometrioid cystadenocarcinoma".
                8441: Use this code if the histology type is "Serous intraepithelial carcinoma" or "Serous tubal intraepithelial carcinoma (STIC)" or "Serous endometrial intraepithelial carcinoma" or "Serous cystadenocarcinoma, NOS" or "Serous adenocarcinoma, NOS" or "Serous carcinoma, NOS" or "Serous papillary adenocarcinoma, NOS".
                8460: Use this code if the histology type is "Serous borderline tumor, micropapillary variant" or "Serous carcinoma, non invasive, low grade" or "Low grade serous carcinoma" or "Papillary serous cystadenocarcinoma" or "Papillary serous adenocarcinoma" or "Micropapillary serous carcinoma".
                8461: Use this code if the histology type is "High grade serous carcinoma" or "Serous surface papillary carcinoma" or "Primary serous papillary carcinoma of peritoneum".
                8480: Use this code if the histology type is "Mucinous adenocarcinoma" or "Acinar adenocarcinoma, mucinous variant" or "Colloid adenocarcinoma" or "Colloid carcinoma" or "Gelatinous adenocarcinoma" or "Gelatinous carcinoma" or "Mucinous carcinoma" or "Mucoid adenocarcinoma" or "Mucoid carcinoma" or "Mucous adenocarcinoma" or "Mucous carcinoma" or "Pseudomyxoma peritonei with unknown primary site" or "Mucinous tubular and spindle cell carcinoma".
                8980: Use this code if the histology type is "Carcinosarcoma, NOS".
                9080: Use this code if the histology type is "Teratoma, malignant, NOS" or "Embryonal teratoma" or "Teratoblastoma, malignant" or "Immature teratoma, malignant" or "Immature teratoma, NOS".
            """
        elif  self.cancerType == 'bladder':
            HistologyRole = """
                8045: Use this code if the histology type is "Combined small cell carcinoma" or "Mixed small cell carcinoma" or "Combined small cell-adenocarcinoma" or "Combined small cell-large cell carcinoma" or "Combined small cell-squamous cell carcinoma".
                8070: Use this code if the histology type is "Squamous cell carcinoma in situ, NOS" or "Epidermoid carcinoma in situ, NOS" or "Intraepidermal carcinoma, NOS" or "Intraepithelial squamous cell carcinoma" or "Squamous cell carcinoma, NOS" or "Squamous cell carcinoma, usual type" or "Epidermoid carcinoma, NOS" or "Squamous carcinoma" or "Squamous cell epithelioma".
                8120: Use this code if the histology type is "Transitional cell carcinoma in situ" or "Urothelial carcinoma in situ" or "Transitional cell carcinoma, NOS" or "Urothelial carcinoma, NOS" or "Transitional carcinoma".
                8122: Use this code if the histology type is "Transitional cell carcinoma, spindle cell" or "Transitional cell carcinoma, sarcomatoid" or "Urothelial carcinoma, spindle cell".
                8130: Use this code if the histology type is "Papillary transitional cell carcinoma, non-invasive" or "Papillary urothelial carcinoma, non-invasive" or "Papillary transitional cell carcinoma" or "Papillary urothelial carcinoma".
                8131: Use this code if the histology type is "Transitional cell carcinoma, micropapillary".
                8140: Use this code if the histology type is "Adenocarcinoma in situ, NOS" or "Adenocarcinoma, NOS" or "Adenocarcinoma, usual type" or "Carcinoma of Skene, Cowper and Littre Glands" or "Endolymphatic sac tumor" or "Parathyroid carcinoma" or "Acinar adenocarcinoma of prostate".
                8154: Use this code if the histology type is "Mixed neuroendocrine non-neuroendocrine neoplasm (MiNEN)" or "Mixed pancreatic endocrine and exocrine tumor, malignant" or "Mixed islet cell and exocrine adenocarcinoma" or "Mixed acinar-endocrine carcinoma" or "Mixed acinar-neuroendocrine carcinoma" or "Mixed acinar-endocrine-ductal carcinoma" or "Mixed ductal-endocrine carcinoma" or "Mixed ductal-neuroendocrine carcinoma" or "Mixed endocrine and exocrine adenocarcinoma".
                8693: Use this code if the histology type is "Extra-adrenal paraganglioma, NOS" or "Nonchromaffin paraganglioma, NOS" or "Chemodectoma" or "Composite paraganglioma".
            """
        elif  self.cancerType == 'nasopharyngeal':
            HistologyRole = """
                8072: Use this code if the histology type is "Squamous cell carcinoma, large cell, nonkeratinizing, NOS" or "Epidermoid carcinoma, large cell, nonkeratinizing" or "Squamous cell carcinoma, nonkeratinizing, NOS".
            """
        elif  self.cancerType == 'salivaryGland':
            HistologyRole = """
                8010: Use this code if the histology type is "Carcinoma in situ, NOS" or "Intraepithelial carcinoma, NOS" or "Carcinoma, NOS" or "Epithelial tumor, malignant" or "Heterotopia-associated carcinoma".
                8082: Use this code if the histology type is "Lymphoepithelial carcinoma" or "Lymphoepithelioma" or "Lymphoepithelioma-like carcinoma" or "Schmincke tumor".
                8200: Use this code if the histology type is "Adenoid cystic carcinoma" or "Cylindroma, NOS" or "Adenocarcinoma, cylindroid" or "Adenocystic carcinoma" or "Bronchial adenoma, cylindroid" or "Thymic carcinoma with adenoid cystic carcinoma-like features".
                8500: Use this code if the histology type is "Intraductal carcinoma, noninfiltrating, NOS" or "Intraductal adenocarcinoma, noninfiltrating, NOS" or "Intraductal carcinoma, NOS" or "Ductal carcinoma in situ, NOS" or "DCIS, NOS" or "DIN 3" or "Ductal intraepithelial neoplasia 3" or "Cystic hypersecretory carcinoma" or "Cystic hypersecretory carcinoma, intraductal" or "Infiltrating duct carcinoma, NOS" or "Invasive breast carcinoma of no special type" or "Duct adenocarcinoma, NOS" or "Duct carcinoma, NOS" or "Ductal carcinoma, NOS" or "Duct cell carcinoma" or "Infiltrating duct adenocarcinoma" or "Basal like carcinoma of breast" or "Adenocarcinoma of mammary gland type" or "Adenocarcinoma of anogenital mammary-like glands" or "Carcinoma of the male breast".
                8562: Use this code if the histology type is "Epithelial-myoepithelial carcinoma".
                8941: Use this code if the histology type is "Carcinoma in pleomorphic adenoma" or "Carcinoma ex pleomorphic adenoma".

            """
        elif  self.cancerType == 'laryngeal':
            HistologyRole = """
                8070: Use this code if the histology type is "Squamous cell carcinoma in situ, NOS" or "Epidermoid carcinoma in situ, NOS" or "Intraepidermal carcinoma, NOS" or "Intraepithelial squamous cell carcinoma" or "Squamous cell carcinoma, NOS" or "Squamous cell carcinoma, usual type" or "Epidermoid carcinoma, NOS" or "Squamous carcinoma" or "Squamous cell epithelioma".
                8071: Use this code if the histology type is "Differentiated intraepithelial neoplasia" or "Differentiated penile intraepithelial neoplasia (PeIN)" or "Differentiated vulva intraepithelial neoplasia (VIN)" or "Squamous cell carcinoma, keratinizing, NOS" or "Epidermoid carcinoma, keratinizing".
                8074: Use this code if the histology type is "Squamous cell carcinoma, spindle cell" or "Epidermoid carcinoma, spindle cell" or "Squamous cell carcinoma, sarcomatoid" or "Pseudovascular squamous cell carcinoma".
                8083: Use this code if the histology type is "Basaloid squamous cell carcinoma" or "Papillary-basaloid carcinoma".
            """
        elif  self.cancerType == 'hematologic':
            HistologyRole = """
                9590: Use this code if the histology type is "Lymphoma, NOS".
                9591: Use this code if the histology type is "Diffuse large B-cell lymphoma (DLBCL)".
                9596: Use this code if the histology type is "T-cell lymphoma, NOS".
                9650: Use this code if the histology type is "Hodgkin lymphoma, NOS".
                9651: Use this code if the histology type is "Nodular sclerosis Hodgkin lymphoma".
                9680: Use this code if the histology type is "Follicular lymphoma, NOS" or "Diffuse large B-cell lymphoma (DLBCL)"
                9684: Use this code if the histology type is "Follicular lymphoma, grade 3B".
                9702: Use this code if the histology type is "Sezary syndrome".
                9731: Use this code if the histology type is "Multiple myeloma".
                9823: Use this code if the histology type is "Acute lymphoblastic leukemia (ALL)".
                9861: Use this code if the histology type is "Acute myeloid leukemia (AML)".
                9871: Use this code if the histology type is "Chronic myeloid leukemia (CML), BCR-ABL1-positive".
                9930: Use this code if the histology type is "Myelodysplastic syndrome (MDS), NOS".
                9940: Use this code if the histology type is "Myeloproliferative neoplasm (MPN), NOS".
                9961: Use this code if the histology type is "Polycythemia vera (PV)"
            """
        else:
            raise ValueError("Unsupported cancer type for Histology Role")
        
        return HistologyRole
        
    def getHistologyCode(self):
        if self.cancerType == 'lung':
            histology_to_code = {
                8010: ["Carcinoma, NOS", "Carcinoma in situ, NOS"],
                8012: ["Large cell carcinoma", "Large cell carcinoma, NOS"],
                8013: ["Large cell neuroendocrine carcinoma", "Combined large cell neuroendocrine carcinoma"],
                8022: ["Pleomorphic carcinoma"],
                8041: ["Small cell carcinoma", "Small cell carcinoma, NOS", "Small cell neuroendocrine carcinoma"],
                8046: ["Non-small cell carcinoma"],
                8070: ["Squamous cell carcinoma", "Squamous cell carcinoma in situ, NOS", "Squamous cell carcinoma, NOS"],
                8071: ["Keratinizing squamous cell carcinoma", "Squamous cell carcinoma, keratinizing, NOS"],
                8072: ["Non-keratinizing carcinoma", "Squamous cell carcinoma, large cell, nonkeratinizing"],
                8140: ["Adenocarcinoma", "Adenocarcinoma invasive", "Adenocarcinoma in situ", "Adenocarcinoma, NOS"],
                8144: ["Enteric adenocarcinoma", "pulmonary intestinal-type adenocarcinoma", "intestinal type adenocarcinoma"],
                8230: ["Solid adenocarcinoma", "Adenocarcinoma, solid predominant", "Duct carcinoma in situ, solid type", "Solid carcinoma, NOS"],
                8240: ["Typical carcinoid", "Carcinoid tumor, malignant"],
                8246: ["Neuroendocrine carcinoma"],
                8249: ["Atypical carcinoid", "Neuroendocrine tumor"],
                8250: ["Adenocarcinoma, lepidic predominant", "Non-mucinous adenocarcinoma in situ", "Non-mucinous adenocarcinoma preinvasive", "Adenocarcinoma in situ, non-mucinous", "Lepidic adenocarcinoma"],
                8253: ["Mucinous carcinoma", "Mucinous adenocarcinoma preinvasive", "Mucinous adenocarcinoma in situ", "Adenocarcinoma in situ, mucinous", "Invasive mucinous adenocarcinoma"],
                8255: ["Adenocarcinoma with mixed subtypes"],
                8256: ["Minimally invasive adenocarcinoma, non-mucinous", "Non-mucinous adenocarcinoma microinvasive", "Non-mucinous adenocarcinoma minimally invasive", "Minimally invasive adenocarcinoma"],
                8260: ["Adenocarcinoma, papillary predominant", "Papillary adenocarcinoma", "Papillary adenocarcinoma, NOS"],
                8265: ["Micropapillary adenocarcinoma", "Adenocarcinoma, micropapillary predominant", "Micropapillary carcinoma, NOS"],
                8430: ["Mucoepidermoid carcinoma"],
                8551: ["Acinar cell cystadenocarcinoma", "Acinar adenocarcinoma", "Adenocarcinoma, acinar predominant"],
                8560: ["Adenosquamous carcinoma"],
                8574: ["Adenocarcinoma with neuroendocrine differentiation"],
                8714: ["PEComa, malignant"],
                8980: ["Carcinosarcoma, NOS"]
            }
        elif self.cancerType == 'breast':
            histology_to_code = {
                8010: ["Carcinoma, NOS"],
                8211: ["Tubular adenocarcinoma", "Tubular carcinoma"],
                8249: ["Atypical carcinoid tumor", "Neuroendocrine carcinoma, moderately differentiated", "Neuroendocrine tumor, grade 2"],
                8401: ["Apocrine adenocarcinoma", "Apocrine carcinoma"],
                8480: ["Mucinous adenocarcinoma", "Acinar adenocarcinoma, mucinous variant", "Colloid adenocarcinoma", "Colloid carcinoma", "Gelatinous adenocarcinoma", "Gelatinous carcinoma", "Mucinous carcinoma", "Mucoid adenocarcinoma", "Mucoid carcinoma", "Mucous adenocarcinoma", "Mucous carcinoma", "Pseudomyxoma peritonei with unknown primary site", "Mucinous tubular and spindle cell carcinoma"], 
                8500: ["Infiltrating duct carcinoma, NOS", "Invasive breast carcinoma of no special type", "Duct adenocarcinoma, NOS", "Duct carcinoma, NOS", "Ductal carcinoma, NOS", "Duct cell carcinoma" or "Infiltrating duct adenocarcinoma" or "Basal like carcinoma of breast", "Adenocarcinoma of mammary gland type", "Adenocarcinoma of anogenital mammary-like glands", "Carcinoma of the male breast", "Intraductal carcinoma, noninfiltrating, NOS", "Intraductal adenocarcinoma, noninfiltrating, NOS", "Intraductal carcinoma, NOS", "Ductal carcinoma in situ, NOS", "DCIS, NOS", "DIN 3", "Ductal intraepithelial neoplasia 3", "Cystic hypersecretory carcinoma", "Cystic hypersecretory carcinoma, intraductal"],
                8503: ["Noninfiltrating intraductal papillary adenocarcinoma", "Intraductal papillary adenocarcinoma, NOS", "DCIS, papillary", "Ductal carcinoma in situ, papillary", "Noninfiltrating intraductal papillary carcinoma" or "Intraductal papilloma with DCIS" or "Intraductal papillary neoplasm with high grade intraepithelial neoplasia", "Intracystic papillary neoplasm with high grade intraepithelial neoplasia", "Intracystic papillary tumor with high grade dysplasia", "Intracystic papillary tumor with high grade intraepithelial neoplasia", "Intraductal papillary neoplasm with high grade dysplasia", "Intraductal papillary tumor with high grade dysplasia", "Intraductal papillary tumor with high grade intraepithelial neoplasia", "Intraductal tubular-papillary neoplasm, high grade", "Intraductal papillary adenocarcinoma with invasion", "Infiltrating papillary adenocarcinoma", "Infiltrating and papillary adenocarcinoma", "Papillary carcinoma of the breast", "Intraductal papillary neoplasm with associated invasive carcinoma", "Intracystic papillary neoplasm with associated invasive carcinoma"],
                8504: ["Encapsulated papillary carcinoma", "Noninfiltrating intracystic carcinoma", "Encysted papillary carcinoma", "Intracystic papillary carcinoma", "Intracystic carcinoma, NOS" or "Intracystic papillary adenocarcinoma" or "Encapsulated papillary carcinoma with invasion", "Encysted papillary carcinoma with invasion", "Intracystic papillary carcinoma with invasion"],
                8507: ["Intraductal micropapillary carcinoma", "Ductal carcinoma in situ, micropapillary", "Intraductal carcinoma,  clinging, high grade", "Invasive micropapillary carcinoma of breast" or "Micropapillary carcinoma of breast"],
                8509: ["Solid papillary carcinoma in situ", "Endocrine mucin-producing sweat gland carcinoma in situ", "Solid papillary carcinoma with invasion" or "Endocrine mucin-producing sweat gland carcinoma"],
                8520: ["Lobular carcinoma in situ, NOS", "LCIS, NOS", "Lobular carcinoma, noninfiltrating" or "Lobular carcinoma in situ, classic" or "Intraductal papilloma with lobular carcinoma in situ" or "Lobular carcinoma, NOS" or "Infiltrating lobular carcinoma, NOS" or "Lobular adenocarcinoma"],
                8522: ["Intraductal carcinoma and lobular carcinoma in situ", "Infiltrating duct and lobular carcinoma" or "Lobular and ductal carcinoma" or "Intraductal and lobular carcinoma" or "Infiltrating duct and lobular carcinoma in situ" or "Infiltrating lobular carcinoma and ductal carcinoma in situ"],
                8540: ["Paget disease, mammary", "Paget disease of breast"],
                8541: ["Paget disease and infiltrating duct carcinoma of breast"],
                8543: ["Paget disease and intraductal carcinoma of breast"],
                8574: ["Adenocarcinoma with neuroendocrine differentiation", "Carcinoma with neuroendocrine differentiation" or "Adenocarcinoma admixed with neuroendocrine carcinoma"],
                9020: ["Phyllodes tumor, malignant", "Cystosarcoma phyllodes, malignant", "Periductal stromal tumor, low grade"] 
            }
        elif self.cancerType == 'oral':
            histology_to_code = {    
                8010: ["Carcinoma, NOS"],
                8211: ["Tubular adenocarcinoma", "Tubular carcinoma"],
                8249: ["Atypical carcinoid tumor", "Neuroendocrine carcinoma, moderately differentiated", "Neuroendocrine tumor, grade 2"],
                8401: ["Apocrine adenocarcinoma", "Apocrine carcinoma"],
                8480: ["Mucinous adenocarcinoma", "Acinar adenocarcinoma, mucinous variant", "Colloid adenocarcinoma", "Colloid carcinoma", "Gelatinous adenocarcinoma", "Gelatinous carcinoma", "Mucinous carcinoma", "Mucoid adenocarcinoma", "Mucoid carcinoma", "Mucous adenocarcinoma", "Mucous carcinoma", "Pseudomyxoma peritonei with unknown primary site", "Mucinous tubular and spindle cell carcinoma"], 
                8500: ["Infiltrating duct carcinoma, NOS", "Invasive breast carcinoma of no special type", "Duct adenocarcinoma, NOS", "Duct carcinoma, NOS", "Ductal carcinoma, NOS", "Duct cell carcinoma" or "Infiltrating duct adenocarcinoma" or "Basal like carcinoma of breast", "Adenocarcinoma of mammary gland type", "Adenocarcinoma of anogenital mammary-like glands", "Carcinoma of the male breast", "Intraductal carcinoma, noninfiltrating, NOS", "Intraductal adenocarcinoma, noninfiltrating, NOS", "Intraductal carcinoma, NOS", "Ductal carcinoma in situ, NOS", "DCIS, NOS", "DIN 3", "Ductal intraepithelial neoplasia 3", "Cystic hypersecretory carcinoma", "Cystic hypersecretory carcinoma, intraductal"],
                8503: ["Noninfiltrating intraductal papillary adenocarcinoma", "Intraductal papillary adenocarcinoma, NOS", "DCIS, papillary", "Ductal carcinoma in situ, papillary", "Noninfiltrating intraductal papillary carcinoma" or "Intraductal papilloma with DCIS" or "Intraductal papillary neoplasm with high grade intraepithelial neoplasia", "Intracystic papillary neoplasm with high grade intraepithelial neoplasia", "Intracystic papillary tumor with high grade dysplasia", "Intracystic papillary tumor with high grade intraepithelial neoplasia", "Intraductal papillary neoplasm with high grade dysplasia", "Intraductal papillary tumor with high grade dysplasia", "Intraductal papillary tumor with high grade intraepithelial neoplasia", "Intraductal tubular-papillary neoplasm, high grade", "Intraductal papillary adenocarcinoma with invasion", "Infiltrating papillary adenocarcinoma", "Infiltrating and papillary adenocarcinoma", "Papillary carcinoma of the breast", "Intraductal papillary neoplasm with associated invasive carcinoma", "Intracystic papillary neoplasm with associated invasive carcinoma"],
                8504: ["Encapsulated papillary carcinoma", "Noninfiltrating intracystic carcinoma", "Encysted papillary carcinoma", "Intracystic papillary carcinoma", "Intracystic carcinoma, NOS" or "Intracystic papillary adenocarcinoma" or "Encapsulated papillary carcinoma with invasion", "Encysted papillary carcinoma with invasion", "Intracystic papillary carcinoma with invasion"],
                8507: ["Intraductal micropapillary carcinoma", "Ductal carcinoma in situ, micropapillary", "Intraductal carcinoma,  clinging, high grade", "Invasive micropapillary carcinoma of breast" or "Micropapillary carcinoma of breast"],
                8509: ["Solid papillary carcinoma in situ", "Endocrine mucin-producing sweat gland carcinoma in situ", "Solid papillary carcinoma with invasion" or "Endocrine mucin-producing sweat gland carcinoma"],
                8520: ["Lobular carcinoma in situ, NOS", "LCIS, NOS", "Lobular carcinoma, noninfiltrating" or "Lobular carcinoma in situ, classic" or "Intraductal papilloma with lobular carcinoma in situ" or "Lobular carcinoma, NOS" or "Infiltrating lobular carcinoma, NOS" or "Lobular adenocarcinoma"],
                8522: ["Intraductal carcinoma and lobular carcinoma in situ", "Infiltrating duct and lobular carcinoma" or "Lobular and ductal carcinoma" or "Intraductal and lobular carcinoma" or "Infiltrating duct and lobular carcinoma in situ" or "Infiltrating lobular carcinoma and ductal carcinoma in situ"],
                8540: ["Paget disease, mammary", "Paget disease of breast"],
                8541: ["Paget disease and infiltrating duct carcinoma of breast"],
                8543: ["Paget disease and intraductal carcinoma of breast"],
                8574: ["Adenocarcinoma with neuroendocrine differentiation", "Carcinoma with neuroendocrine differentiation" or "Adenocarcinoma admixed with neuroendocrine carcinoma"],
                9020: ["Phyllodes tumor, malignant", "Cystosarcoma phyllodes, malignant", "Periductal stromal tumor, low grade"] 
            }
        elif self.cancerType == 'liver':
            histology_to_code = {    
                8010: ["Carcinoma in situ, NOS", "Intraepithelial carcinoma, NOS", "Carcinoma, NOS", "Epithelial tumor, malignant", "Heterotopia-associated carcinoma"],
                8020: ["Carcinoma, undifferentiated, NOS", "Carcinoma, poorly differentiated, NOS", "Anaplastic undifferentiated carcinoma", "Dedifferentiated carcinoma"],
                8030: ["Giant cell and spindle cell carcinoma"],
                8033: ["Pseudosarcomatous carcinoma", "Sarcomatoid carcinoma"],
                8140: ["Adenocarcinoma in situ, NOS", "Adenocarcinoma, NOS", "Adenocarcinoma, usual type", "Carcinoma of Skene, Cowper and Littre Glands", "Endolymphatic sac tumor", "Parathyroid carcinoma", "Acinar adenocarcinoma of prostate"],
                8160: ["Cholangiocarcinoma", "Bile duct adenocarcinoma", "Bile duct carcinoma"],
                8170: ["Hepatocellular carcinoma, NOS", "Hepatoma, NOS", "Hepatocarcinoma", "Hepatoma, malignant", "Liver cell carcinoma"],
                8180: ["Combined hepatocellular carcinoma and cholangiocarcinoma", "Hepatocholangiocarcinoma", "Mixed hepatocellular and bile duct carcinoma"],
                8503: ["Noninfiltrating intraductal papillary adenocarcinoma", "Intraductal papillary adenocarcinoma, NOS", "Intraductal papillary carcinoma, NOS", "DCIS, papillary", "Ductal carcinoma in situ, papillary", "Noninfiltrating intraductal papillary carcinoma", "Intraductal papilloma with DCIS", "Intraductal papillary neoplasm with high grade intraepithelial neoplasia", "Intracystic papillary neoplasm with high grade intraepithelial neoplasia", "Intracystic papillary tumor with high grade dysplasia", "Intracystic papillary tumor with high grade intraepithelial neoplasia", "Intraductal papillary neoplasm with high grade dysplasia", "Intraductal papillary tumor with high grade dysplasia", "Intraductal papillary tumor with high grade intraepithelial neoplasia", "Intraductal tubular-papillary neoplasm, high grade", "Intraductal papillary adenocarcinoma with invasion", "Infiltrating papillary adenocarcinoma", "Infiltrating and papillary adenocarcinoma", "Papillary carcinoma of the breast", "Intraductal papillary neoplasm with associated invasive carcinoma", "Intracystic papillary neoplasm with associated invasive carcinoma"],
                9120: ["Hemangiosarcoma", "Angiosarcoma"],
                9133: ["Epithelioid hemangioendothelioma, NOS", "Epithelioid hemangioendothelioma, malignant", "Intravascular bronchial alveolar tumor"]
            }
        elif self.cancerType == 'colorectal':
            histology_to_code = {    
                8010: ["Carcinoma, NOS"],
                8033: ["Epithelioid hemangioendothelioma, NOS", "Epithelioid hemangioendothelioma, malignant", "Intravascular bronchial alveolar tumor"],
                8070: ["Squamous cell carcinoma, NOS", "Squamous cell carcinoma in situ", "Squamous cell carcinoma"],
                8140: ["Adenocarcinoma in situ, NOS", "Adenocarcinoma, NOS", "Adenocarcinoma, usual type", "Carcinoma of Skene, Cowper and Littre Glands", "Endolymphatic sac tumor", "Parathyroid carcinoma", "Acinar adenocarcinoma of prostate"],
                8152: ["Glucagonoma, NOS", "Alpha cell tumor, NOS", "Enteroglucagonoma, NOS", "Glucagon-like peptide-producing tumor", "L-cell tumor", "Pancreatic peptide and pancreatic peptide-like peptide within terminal tyrosine amide producing tumor", "PP/PYY producing tumor"],
                8211: ["Tubular adenocarcinoma", "Tubular carcinoma"],
                8240: ["Carcinoid tumor, NOS", "Carcinoid, NOS", "Bronchial adenoma, carcinoid", "Neuroendocrine carcinoma, low grade", "Neuroendocrine carcinoma, well-differentiated", "Neuroendocrine tumor, grade I", "Typical carcinoid"],
                8244: ["Mixed adenoneuroendocrine carcinoma", "Combined carcinoid and adenocarcinoma", "Combined/mixed carcinoid and adenocarcinoma", "Composite carcinoid", "MANEC", "Mixed carcinoid-adenocarcinoma"],
                8249: ["Atypical carcinoid tumor", "Neuroendocrine carcinoma, moderately differentiated", "Neuroendocrine tumor, grade 2"],
                8261: ["Adenocarcinoma in situ in villous adenoma", "Adenocarcinoma in villous adenoma"],
                8263: ["Adenocarcinoma in situ in tubulovillous adenoma", "Adenocarcinoma in tubulovillous adenoma", "Villoglandular carcinoma", "Villoglandular variant of endometrioid adenocarcinoma", "Papillotubular adenocarcinoma", "Tubulopapillary adenocarcinoma"],
                8480: ["Mucinous adenocarcinoma", "Acinar adenocarcinoma, mucinous variant", "Colloid adenocarcinoma", "Colloid carcinoma", "Gelatinous adenocarcinoma", "Gelatinous carcinoma", "Mucinous carcinoma", "Mucoid adenocarcinoma",  "Mucoid carcinoma", "Mucous adenocarcinoma", "Mucous carcinoma", "Pseudomyxoma peritonei with unknown primary site", "Mucinous tubular and spindle cell carcinoma"],
                8490: ["Signet ring cell carcinoma", "Signet ring cell adenocarcinoma", "Acinar adenocarcinoma, signet ring-like variant", "Mucinous carcinoma, signet ring cell type", "Poorly cohesive carcinoma", "Signet ring cell/histiocytoid carcinoma"], 
                8720: ["Melanoma in situ", "Malignant melanoma, NOS", "Melanoma, NOS", "Nevoid melanoma"],
                8936: ["Gastrointestinal stromal sarcoma", "Gastrointestinal stromal tumor, malignant", "GIST, malignant"]
            }
        elif self.cancerType == 'uterus':
            histology_to_code = {    
                8020: ["Carcinoma, undifferentiated, NOS", "Carcinoma, poorly differentiated, NOS", "Anaplastic undifferentiated carcinoma", "Dedifferentiated carcinoma"],
                8041: ["Small cell carcinoma, NOS", "Reserve cell carcinoma", "Round cell carcinoma", "Small cell neuroendocrine carcinoma", "Small cell carcinoma, pulmonary type"],
                8140: ["Adenocarcinoma in situ, NOS", "Adenocarcinoma, NOS", "Adenocarcinoma, usual type", "Carcinoma of Skene, Cowper and Littre Glands", "Endolymphatic sac tumor", "Parathyroid carcinoma", "Acinar adenocarcinoma of prostate"],
                8249: ["Atypical carcinoid tumor", "Neuroendocrine carcinoma, moderately differentiated", "Neuroendocrine tumor, grade 2"],
                8310: ["Clear cell adenocarcinoma, NOS", "Clear cell carcinoma", "Clear cell adenocarcinoma, mesonephroid", "Clear cell renal cell carcinoma"],
                8323: ["Mixed cell adenocarcinoma"],
                8380: ["Endometrioid intraepithelial neoplasia", "Atypical hyperplasia of the endometrium", "Endometrioid adenocarcinoma, NOS", "Endometrioid carcinoma, NOS", "Endometrioid cystadenocarcinoma"],
                8441: ["Serous intraepithelial carcinoma", "Serous tubal intraepithelial carcinoma (STIC)", "Serous endometrial intraepithelial carcinoma", "Serous cystadenocarcinoma, NOS", "Serous adenocarcinoma, NOS", "Serous carcinoma, NOS", "Serous papillary adenocarcinoma, NOS"],
                8805: ["Undifferentiated sarcoma", "Desmoplastic small round cell tumor"],
                8890: ["Leiomyosarcoma, NOS"],
                8900: ["Rhabdomyosarcoma, NOS", "Rhabdosarcoma"],
                8896: ["Myxoid leiomyosarcoma"],
                8930: ["Endometrial stromal sarcoma, NOS", "Endometrial sarcoma, NOS", "Endometrial stromal sarcoma, high grade", "Endometrioid stromal sarcoma, high grade"],
                8935: ["Stromal sarcoma, NOS"],
                8980: ["Carcinosarcoma, NOS"],
                9110: ["Mesonephroma, malignant", "Mesonephroma, NOS", "Mesonephric adenocarcinoma", "Wolffian duct carcinoma", "Adenocarcinoma of rete ovarii"] 
            }    
        elif self.cancerType == 'prostate':
            histology_to_code = {    
                8041: ["Small cell carcinoma, NOS", "Reserve cell carcinoma", "Round cell carcinoma", "Small cell neuroendocrine carcinoma"],
                8140: ["Adenocarcinoma in situ, NOS", "Adenocarcinoma, NOS", "Adenocarcinoma, usual type", "Carcinoma of Skene, Cowper and Littre Glands", "Endolymphatic sac tumor", "Parathyroid carcinoma", "Acinar adenocarcinoma of prostate"],
                8148: ["Glandular intraepithelial neoplasia, high grade", "Glandular intraepithelial neoplasia, grade III", "Flat intraepithelial neoplasia, high grade", "Biliary intraepithelial neoplasia, high grade", "Biliary intraepithelial neoplasia, grade 3 (BilIN-3)", "Esophageal glandular dysplasia (intraepithelial neoplasia), high grade", "Esophageal intraepithelial neoplasia, high grade", "Flat intraepithelial glandular neoplasia, high grade", "Flat intraepithelial neoplasia (dysplasia), high grade", "Prostatic intraepithelial neoplasia, grade III", "PIN III"],
                8523: ["Infiltrating duct mixed with other types of carcinoma", "Infiltrating duct and colloid carcinoma", "Infiltrating duct and cribriform carcinoma", "Infiltrating duct and mucinous carcinoma", "Infiltrating duct and tubular carcinoma"]
            }
        elif self.cancerType == 'esophageal':
            histology_to_code = {    
                8041: ["Small cell carcinoma, NOS", "Reserve cell carcinoma", "Round cell carcinoma", "Small cell neuroendocrine carcinoma", "Small cell carcinoma, pulmonary type"],
                8070: ["Squamous cell carcinoma in situ, NOS", "Epidermoid carcinoma in situ, NOS", "Intraepidermal carcinoma, NOS", "Intraepithelial squamous cell carcinoma"],
                8077: ["Squamous intraepithelial neoplasia, high grade", "Squamous intraepithelial neoplasia, grade III", "Squamous dysplasia, high grade", "High grade intra-epithelial lesion", "Anal intraepithelial neoplasia, grade III", "AIN III", "Cervical intraepithelial neoplasia, grade III", "CIN III, NOS", "CIN III with severe dysplasia", "Esophageal squamous intraepithelial neoplasia (dysplasia), high grade", "Vaginal intraepithelial neoplasia, grade III", "VAIN III", "Vulvar intraepithelial neoplasia, grade III", "VIN III"],
                8140: ["Adenocarcinoma in situ, NOS", "Adenocarcinoma, NOS", "Adenocarcinoma, usual type", "Carcinoma of Skene, Cowper and Littre Glands", "Endolymphatic sac tumor", "Parathyroid carcinoma" or "Acinar adenocarcinoma of prostate"],
                8560: ["Adenosquamous carcinoma", "Mixed adenocarcinoma and epidermoid carcinoma", "Mixed adenocarcinoma and squamous cell carcinoma", "Squamoid eccrine ductal carcinoma"],
                8936: ["Gastrointestinal stromal sarcoma", "Gastrointestinal stromal tumor, malignant", "GIST, malignant"] 
            }
        elif self.cancerType == 'gastric ':
            histology_to_code = {    
                8010: ["Carcinoma in situ, NOS", "Intraepithelial carcinoma, NOS", "Carcinoma, NOS", "Epithelial tumor, malignant", "Heterotopia-associated carcinoma"],
                8020: ["Carcinoma, undifferentiated, NOS", "Carcinoma, poorly differentiated, NOS", "Anaplastic undifferentiated carcinoma", "Dedifferentiated carcinoma"],
                8140: ["Adenocarcinoma in situ, NOS", "Adenocarcinoma, NOS", "Adenocarcinoma, usual type", "Carcinoma of Skene, Cowper and Littre Glands", "Endolymphatic sac tumor", "Parathyroid carcinoma", "Acinar adenocarcinoma of prostate"],
                8144: ["Adenocarcinoma, intestinal type", "Adenocarcinoma, enteric", "Carcinoma, intestinal type"],
                8148: ["Glandular intraepithelial neoplasia, high grade", "Glandular intraepithelial neoplasia, grade III", "Flat intraepithelial neoplasia, high grade", "Biliary intraepithelial neoplasia, high grade", "Biliary intraepithelial neoplasia, grade 3 (BilIN-3)", "Esophageal glandular dysplasia (intraepithelial neoplasia), high grade", "Esophageal intraepithelial neoplasia, high grade", "Flat intraepithelial glandular neoplasia, high grade", "Flat intraepithelial neoplasia (dysplasia), high grade", "Prostatic intraepithelial neoplasia, grade III", "PIN III", "Prostatic intraepithelial neoplasia, high grade"],
                8211: ["Tubular adenocarcinoma", "Tubular carcinoma"],
                8244: ["Mixed adenoneuroendocrine carcinoma", "Combined carcinoid and adenocarcinoma", "Combined/mixed carcinoid and adenocarcinoma", "Composite carcinoid", "MANEC", "Mixed carcinoid-adenocarcinoma"],
                8246: ["Neuroendocrine carcinoma, NOS", "Poorly differentiated neuroendocrine neoplasm"],
                8490: ["Signet ring cell carcinoma", "Signet ring cell adenocarcinoma", "Acinar adenocarcinoma, signet ring-like variant", "Mucinous carcinoma, signet ring cell type", "Poorly cohesive carcinoma", "Signet ring cell/histiocytoid carcinoma"],
                8500: ["Intraductal carcinoma, noninfiltrating, NOS", "Intraductal adenocarcinoma, noninfiltrating, NOS", "Intraductal carcinoma, NOS", "Ductal carcinoma in situ, NOS", "DCIS, NOS", "DIN 3", "Ductal intraepithelial neoplasia 3", "Cystic hypersecretory carcinoma", "Cystic hypersecretory carcinoma, intraductal"],
                8936: ["Gastrointestinal stromal sarcoma", "Gastrointestinal stromal tumor, malignant", "GIST, malignant"] 
            }
        elif self.cancerType == 'cervical':
            histology_to_code = {    
                8000: ["Neoplasm, malignant", "Blastoma, NOS", "Tumor, malignant, NOS", "Cancer", "Malignancy", "Unclassified tumor, malignant"],
                8010: ["Carcinoma in situ, NOS", "Intraepithelial carcinoma, NOS", "Carcinoma, NOS", "Epithelial tumor, malignant", "Heterotopia-associated carcinoma"],
                8020: ["Carcinoma, undifferentiated, NOS", "Carcinoma, poorly differentiated, NOS", "Anaplastic undifferentiated carcinoma", "Dedifferentiated carcinoma"],
                8041: ["Small cell carcinoma, NOS", "Reserve cell carcinoma", "Round cell carcinoma", "Small cell neuroendocrine carcinoma", "Small cell carcinoma, pulmonary type"],
                8045: ["Combined small cell carcinoma", "Mixed small cell carcinoma", "Combined small cell-adenocarcinoma", "Combined small cell-large cell carcinoma", "Combined small cell-squamous cell carcinoma"],
                8070: ["Squamous cell carcinoma in situ, NOS", "Epidermoid carcinoma in situ, NOS", "Intraepidermal carcinoma, NOS", "Intraepithelial squamous cell carcinoma"],
                8071: ["Differentiated intraepithelial neoplasia", "Differentiated penile intraepithelial neoplasia (PeIN)", "Differentiated vulva intraepithelial neoplasia (VIN)"],
                8072: ["Squamous cell carcinoma, large cell, nonkeratinizing, NOS", "Epidermoid carcinoma, large cell, nonkeratinizing", "Squamous cell carcinoma, nonkeratinizing, NOS"],
                8077: ["Squamous intraepithelial neoplasia, high grade", "Squamous intraepithelial neoplasia, grade III", "Squamous dysplasia, high grade", "High grade intra-epithelial lesion", "Anal intraepithelial neoplasia, grade III", "AIN III", "Cervical intraepithelial neoplasia, grade III", "CIN III, NOS", "CIN III with severe dysplasia", "Esophageal squamous intraepithelial neoplasia (dysplasia), high grade", "Vaginal intraepithelial neoplasia, grade III", "VAIN III", "Vulvar intraepithelial neoplasia, grade III", "VIN III"],
                8085: ["Squamous cell carcinoma, HPV-positive"],
                8140: ["Adenocarcinoma in situ, NOS", "Adenocarcinoma, NOS", "Adenocarcinoma, usual type", "Carcinoma of Skene, Cowper and Littre Glands", "Endolymphatic sac tumor", "Parathyroid carcinoma", "Acinar adenocarcinoma of prostate"],
                8482: ["Mucinous adenocarcinoma, endocervical type", "Mucinous adenocarcinoma, endocervical, gastric type"],
                8560: ["Adenosquamous carcinoma", "Mixed adenocarcinoma and epidermoid carcinoma", "Mixed adenocarcinoma and squamous cell carcinoma", "Squamoid eccrine ductal carcinoma"] 
            }
        elif self.cancerType == 'ovarian':
            histology_to_code = {    
                8010: ["Carcinoma in situ, NOS", "Intraepithelial carcinoma, NOS", "Carcinoma, NOS", "Epithelial tumor, malignant", "Heterotopia-associated carcinoma"],
                8041: ["Small cell carcinoma, NOS", "Reserve cell carcinoma", "Round cell carcinoma", "Small cell neuroendocrine carcinoma", "Small cell carcinoma, pulmonary type"],
                8070: ["Squamous cell carcinoma in situ, NOS", "Epidermoid carcinoma in situ, NOS", "Intraepidermal carcinoma, NOS", "Intraepithelial squamous cell carcinoma", "Squamous cell carcinoma, NOS", "Squamous cell carcinoma, usual type", "Epidermoid carcinoma, NOS", "Squamous carcinoma", "Squamous cell epithelioma"],
                8310: ["Clear cell adenocarcinoma, NOS", "Clear cell carcinoma", "Clear cell adenocarcinoma, mesonephroid", "Clear cell renal cell carcinoma"],
                8380: ["Endometrioid intraepithelial neoplasia", "Atypical hyperplasia of the endometrium", "Endometrioid adenocarcinoma, NOS", "Endometrioid carcinoma, NOS", "Endometrioid cystadenocarcinoma"],
                8441: ["Serous intraepithelial carcinoma", "Serous tubal intraepithelial carcinoma (STIC)", "Serous endometrial intraepithelial carcinoma", "Serous cystadenocarcinoma, NOS", "Serous adenocarcinoma, NOS", "Serous carcinoma, NOS", "Serous papillary adenocarcinoma, NOS"],
                8460: ["Serous borderline tumor, micropapillary variant", "Serous carcinoma, non invasive, low grade", "Low grade serous carcinoma", "Papillary serous cystadenocarcinoma", "Papillary serous adenocarcinoma", "Micropapillary serous carcinoma"],
                8461: ["High grade serous carcinoma", "Serous surface papillary carcinoma", "Primary serous papillary carcinoma of peritoneum"],
                8480: ["Mucinous adenocarcinoma", "Acinar adenocarcinoma, mucinous variant", "Colloid adenocarcinoma", "Colloid carcinoma", "Gelatinous adenocarcinoma", "Gelatinous carcinoma", "Mucinous carcinoma", "Mucoid adenocarcinoma", "Mucoid carcinoma", "Mucous adenocarcinoma", "Mucous carcinoma", "Pseudomyxoma peritonei with unknown primary site", "Mucinous tubular and spindle cell carcinoma"],
                8980: ["Carcinosarcoma, NOS"],
                9080: ["Teratoma, malignant, NOS", "Embryonal teratoma", "Teratoblastoma, malignant", "Immature teratoma, malignant", "Immature teratoma, NOS"]
            }
        elif self.cancerType == 'bladder':
            histology_to_code = {    
                8045: ["Combined small cell carcinoma", "Mixed small cell carcinoma", "Combined small cell-adenocarcinoma", "Combined small cell-large cell carcinoma", "Combined small cell-squamous cell carcinoma"],
                8070: ["Squamous cell carcinoma in situ, NOS", "Epidermoid carcinoma in situ, NOS", "Intraepidermal carcinoma, NOS", "Intraepithelial squamous cell carcinoma", "Squamous cell carcinoma, NOS", "Squamous cell carcinoma, usual type", "Epidermoid carcinoma, NOS", "Squamous carcinoma", "Squamous cell epithelioma"],
                8120: ["Transitional cell carcinoma in situ", "Urothelial carcinoma in situ", "Transitional cell carcinoma, NOS", "Urothelial carcinoma, NOS", "Transitional carcinoma"],
                8122: ["Transitional cell carcinoma, spindle cell", "Transitional cell carcinoma, sarcomatoid", "Urothelial carcinoma, spindle cell"],
                8130: ["Papillary transitional cell carcinoma, non-invasive", "Papillary urothelial carcinoma, non-invasive", "Papillary transitional cell carcinoma", "Papillary urothelial carcinoma"],
                8131: ["Transitional cell carcinoma, micropapillary"],
                8140: ["Adenocarcinoma in situ, NOS", "Adenocarcinoma, NOS", "Adenocarcinoma, usual type", "Carcinoma of Skene, Cowper and Littre Glands", "Endolymphatic sac tumor", "Parathyroid carcinoma", "Acinar adenocarcinoma of prostate"],
                8154: ["Mixed neuroendocrine non-neuroendocrine neoplasm (MiNEN)", "Mixed pancreatic endocrine and exocrine tumor, malignant", "Mixed islet cell and exocrine adenocarcinoma", "Mixed acinar-endocrine carcinoma", "Mixed acinar-neuroendocrine carcinoma", "Mixed acinar-endocrine-ductal carcinoma", "Mixed ductal-endocrine carcinoma", "Mixed ductal-neuroendocrine carcinoma", "Mixed endocrine and exocrine adenocarcinoma"],
                8693: ["Extra-adrenal paraganglioma, NOS", "Nonchromaffin paraganglioma, NOS", "Chemodectoma", "Composite paraganglioma"] 
            }
        elif self.cancerType == 'nasopharyngeal':
            histology_to_code = {    
                8072: ["Squamous cell carcinoma, large cell, nonkeratinizing, NOS", "Epidermoid carcinoma, large cell, nonkeratinizing", "Squamous cell carcinoma, nonkeratinizing, NOS"]
            }
        elif self.cancerType == 'salivaryGland':
            histology_to_code = {    
                8010: ["Carcinoma in situ, NOS", "Intraepithelial carcinoma, NOS", "Carcinoma, NOS", "Epithelial tumor, malignant", "Heterotopia-associated carcinoma"],
                8082: ["Lymphoepithelial carcinoma", "Lymphoepithelioma", "Lymphoepithelioma-like carcinoma", "Schmincke tumor"],
                8200: ["Adenoid cystic carcinoma", "Cylindroma, NOS", "Adenocarcinoma, cylindroid", "Adenocystic carcinoma", "Bronchial adenoma, cylindroid", "Thymic carcinoma with adenoid cystic carcinoma-like features"],
                8500: ["Intraductal carcinoma, noninfiltrating, NOS", "Intraductal adenocarcinoma, noninfiltrating, NOS", "Intraductal carcinoma, NOS", "Ductal carcinoma in situ, NOS", "DCIS, NOS", "DIN 3", "Ductal intraepithelial neoplasia 3", "Cystic hypersecretory carcinoma", "Cystic hypersecretory carcinoma, intraductal", "Infiltrating duct carcinoma, NOS", "Invasive breast carcinoma of no special type", "Duct adenocarcinoma, NOS", "Duct carcinoma, NOS", "Ductal carcinoma, NOS", "Duct cell carcinoma", "Infiltrating duct adenocarcinoma", "Basal like carcinoma of breast", "Adenocarcinoma of mammary gland type", "Adenocarcinoma of anogenital mammary-like glands", "Carcinoma of the male breast"],
                8562: ["Epithelial-myoepithelial carcinoma"],
                8941: ["Carcinoma in pleomorphic adenoma", "Carcinoma ex pleomorphic adenoma"] 
            }    
        elif self.cancerType == 'Laryngeal':
            histology_to_code = {    
                8070: ["Squamous cell carcinoma in situ, NOS", "Epidermoid carcinoma in situ, NOS", "Intraepidermal carcinoma, NOS", "Intraepithelial squamous cell carcinoma", "Squamous cell carcinoma, NOS", "Squamous cell carcinoma, usual type", "Epidermoid carcinoma, NOS", "Squamous carcinoma", "Squamous cell epithelioma"],
                8071: ["Differentiated intraepithelial neoplasia", "Differentiated penile intraepithelial neoplasia (PeIN)", "Differentiated vulva intraepithelial neoplasia (VIN)", "Squamous cell carcinoma, keratinizing, NOS", "Epidermoid carcinoma, keratinizing"],
                8074: ["Squamous cell carcinoma, spindle cell", "Epidermoid carcinoma, spindle cell", "Squamous cell carcinoma, sarcomatoid", "Pseudovascular squamous cell carcinoma"],
                8083: ["Basaloid squamous cell carcinoma", "Papillary-basaloid carcinoma"] 
            } 
        elif self.cancerType == 'hematologic':
            histology_to_code = {    
                9590: ["Lymphoma, NOS"],
                9591: ["Diffuse large B-cell lymphoma (DLBCL)"],
                9596: ["T-cell lymphoma, NOS"],
                9650: ["Hodgkin lymphoma, NOS"],
                9651: ["Nodular sclerosis Hodgkin lymphoma"],
                9680: ["Follicular lymphoma, NOS" or "Diffuse large B-cell lymphoma (DLBCL)"],
                9684: ["Follicular lymphoma, grade 3B"],
                9702: ["Sezary syndrome"],
                9731: ["Multiple myeloma"],
                9823: ["Acute lymphoblastic leukemia (ALL)"],
                9861: ["Acute myeloid leukemia (AML)"],
                9871: ["Chronic myeloid leukemia (CML), BCR-ABL1-positive"],
                9930: ["Myelodysplastic syndrome (MDS), NOS"],
                9940: ["Myeloproliferative neoplasm (MPN), NOS"],
                9961: ["Polycythemia vera (PV)"] 
            } 
        return histology_to_code