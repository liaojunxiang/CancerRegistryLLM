def get_cancer_specific_config(task_name: str, cancer_type: str):
    """
    Get cancer-specific configuration (field_map defaults and anatomy system).
    Returns default values for NA filling based on cancer type and task.
    """
    # Define defaults for each task and cancer combination
    config_map = {
        'casiteLaterality': {
            'bladder': {'CASITE': 'C670', 'LATERALITY': '2'},
            'breast': {'CASITE': 'C500', 'LATERALITY': '2'},
            'cervical': {'CASITE': 'C530', 'LATERALITY': '2'},
            'colorectal': {'CASITE': 'C180', 'LATERALITY': '2'},
            'esophageal': {'CASITE': 'C150', 'LATERALITY': '2'},
            'gastric': {'CASITE': 'C161', 'LATERALITY': '2'},
            'hematologic': {'CASITE': 'C420', 'LATERALITY': '2'},
            'laryngeal': {'CASITE': 'C320', 'LATERALITY': '2'},
            'liver': {'CASITE': 'C220', 'LATERALITY': '2'},
            'lung': {'CASITE': 'C341', 'LATERALITY': '2'},
            'nasopharyngeal': {'CASITE': 'C110', 'LATERALITY': '2'},
            'oral': {'CASITE': 'C020', 'LATERALITY': '2'},
            'ovarian': {'CASITE': 'C560', 'LATERALITY': '2'},
            'prostate': {'CASITE': 'C619', 'LATERALITY': '2'},
            'salivary_gland': {'CASITE': 'C070', 'LATERALITY': '2'},
            'uterus': {'CASITE': 'C540', 'LATERALITY': '2'},
        },
        'histology': {
            'bladder': {'HISTOLOGY': '8120'},
            'breast': {'HISTOLOGY': '8500'},
            'cervical': {'HISTOLOGY': '8070'},
            'colorectal': {'HISTOLOGY': '8140'},
            'esophageal': {'HISTOLOGY': '8140'},
            'gastric': {'HISTOLOGY': '8140'},
            'hematologic': {'HISTOLOGY': '9590'},
            'laryngeal': {'HISTOLOGY': '8070'},
            'liver': {'HISTOLOGY': '8170'},
            'lung': {'HISTOLOGY': '8140'},
            'nasopharyngeal': {'HISTOLOGY': '8072'},
            'oral': {'HISTOLOGY': '8070'},
            'ovarian': {'HISTOLOGY': '8441'},
            'prostate': {'HISTOLOGY': '8140'},
            'salivary_gland': {'HISTOLOGY': '8200'},
            'uterus': {'HISTOLOGY': '8380'},
        },
        'gradeP': {
            'bladder': {'GRADE_P': '9'},
            'breast': {'GRADE_P': '9'},
            'cervical': {'GRADE_P': '9'},
            'colorectal': {'GRADE_P': '9'},
            'esophageal': {'GRADE_P': '9'},
            'gastric': {'GRADE_P': '9'},
            'hematologic': {'GRADE_P': '9'},
            'laryngeal': {'GRADE_P': '9'},
            'liver': {'GRADE_P': '9'},
            'lung': {'GRADE_P': '9'},
            'nasopharyngeal': {'GRADE_P': '9'},
            'oral': {'GRADE_P': '9'},
            'ovarian': {'GRADE_P': '9'},
            'prostate': {'GRADE_P': '9'},
            'salivary_gland': {'GRADE_P': '9'},
            'uterus': {'GRADE_P': '9'},
        },
        'nodeExaminedNodePositive': {
            'bladder': {'NODE_EXAMINED': '00', 'NODE_POSITIVE': '98'},
            'breast': {'NODE_EXAMINED': '00', 'NODE_POSITIVE': '98'},
            'cervical': {'NODE_EXAMINED': '00', 'NODE_POSITIVE': '98'},
            'colorectal': {'NODE_EXAMINED': '00', 'NODE_POSITIVE': '98'},
            'esophageal': {'NODE_EXAMINED': '00', 'NODE_POSITIVE': '98'},
            'gastric': {'NODE_EXAMINED': '00', 'NODE_POSITIVE': '98'},
            'hematologic': {'NODE_EXAMINED': '00', 'NODE_POSITIVE': '98'},
            'laryngeal': {'NODE_EXAMINED': '00', 'NODE_POSITIVE': '98'},
            'liver': {'NODE_EXAMINED': '00', 'NODE_POSITIVE': '98'},
            'lung': {'NODE_EXAMINED': '00', 'NODE_POSITIVE': '98'},
            'nasopharyngeal': {'NODE_EXAMINED': '00', 'NODE_POSITIVE': '98'},
            'oral': {'NODE_EXAMINED': '00', 'NODE_POSITIVE': '98'},
            'ovarian': {'NODE_EXAMINED': '00', 'NODE_POSITIVE': '98'},
            'prostate': {'NODE_EXAMINED': '00', 'NODE_POSITIVE': '98'},
            'salivary_gland': {'NODE_EXAMINED': '00', 'NODE_POSITIVE': '98'},
            'uterus': {'NODE_EXAMINED': '00', 'NODE_POSITIVE': '98'},
        },
        'pathTNM': {
            'bladder': {'PATH_T': '02', 'PATH_N': 'X', 'PATH_M': 'B'},
            'breast': {'PATH_T': '02', 'PATH_N': 'X', 'PATH_M': 'B'},
            'cervical': {'PATH_T': '02', 'PATH_N': 'X', 'PATH_M': 'B'},
            'colorectal': {'PATH_T': '02', 'PATH_N': 'X', 'PATH_M': 'B'},
            'esophageal': {'PATH_T': '02', 'PATH_N': 'X', 'PATH_M': 'B'},
            'gastric': {'PATH_T': '02', 'PATH_N': 'X', 'PATH_M': 'B'},
            'hematologic': {'PATH_T': '02', 'PATH_N': 'X', 'PATH_M': 'B'},
            'laryngeal': {'PATH_T': '02', 'PATH_N': 'X', 'PATH_M': 'B'},
            'liver': {'PATH_T': '02', 'PATH_N': 'X', 'PATH_M': 'B'},
            'lung': {'PATH_T': '02', 'PATH_N': 'X', 'PATH_M': 'B'},
            'nasopharyngeal': {'PATH_T': '02', 'PATH_N': 'X', 'PATH_M': 'B'},
            'oral': {'PATH_T': '02', 'PATH_N': 'X', 'PATH_M': 'B'},
            'ovarian': {'PATH_T': '02', 'PATH_N': 'X', 'PATH_M': 'B'},
            'prostate': {'PATH_T': '02', 'PATH_N': 'X', 'PATH_M': 'B'},
            'salivary_gland': {'PATH_T': '02', 'PATH_N': 'X', 'PATH_M': 'B'},
            'uterus': {'PATH_T': '02', 'PATH_N': 'X', 'PATH_M': 'B'},
        }
    }
    
    if task_name not in config_map:
        raise ValueError(f"Unknown task: {task_name}")
    if cancer_type not in config_map[task_name]:
        raise ValueError(f"Unknown cancer type: {cancer_type} for task {task_name}")
    
    return config_map[task_name][cancer_type]