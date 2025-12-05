
from typing import Dict, Any

extraction_request_example: Dict[str, Any] ={
  "cancerType": "bladder",
  "patientId": "LUNG_0001",
  "reports": [
    {
      "ReportDate": "2023-07-18",
      "ReportType": "Imaging",
      "ReportContent": "CT scan of the chest revealed a 3.2 cm spiculated mass in the right upper lobe. No evidence of pleural effusion. No obvious mediastinal lymphadenopathy. Suggested malignancy."
    },
    {
      "ReportDate": "2023-08-02",
      "ReportType": "Clinical",
      "ReportContent": "Patient presented with chronic cough and mild dyspnea. Smoker with 20 pack-years. Recommended biopsy for confirmation. No evidence of distant metastasis from physical exam."
    },
    {
      "ReportDate": "2023-08-10",
      "ReportType": "Pathology",
      "ReportContent": "Bronchoscopic biopsy performed. Histology shows invasive adenocarcinoma, moderately differentiated. Tumor cells positive for TTF-1, Napsin-A. No lymphovascular invasion identified. No bone, pleural, or vascular involvement reported."
    },
    {
      "ReportDate": "2023-09-05",
      "ReportType": "OpNote",
      "ReportContent": "Right upper lobectomy performed. Tumor size measured 3.1 x 2.8 x 2.5 cm. No visceral pleural invasion. Surgical margins free of tumor. 12 lymph nodes dissected (stations 4R, 7, 10R). All nodes negative for metastasis (0/12)."
    },
    {
      "ReportDate": "2023-09-12",
      "ReportType": "Pathology",
      "ReportContent": "Final surgical pathology: Adenocarcinoma, moderately differentiated. Tumor size 3.1 cm. No lymph node metastasis (pN0). No distant metastasis. Final stage pT2aN0M0 according to AJCC 8th edition."
    },
    {
      "ReportDate": "2023-12-30",
      "ReportType": "Clinical",
      "ReportContent": "Follow-up 3 months post-surgery. No evidence of recurrence. CEA levels within normal range. Patient reports mild postoperative cough but improving."
    }
  ]
}

