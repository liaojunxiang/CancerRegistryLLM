def get_cancer_specific_config(task_name: str, cancer_type: str):
    """
    Get cancer-specific configuration (field_map defaults and anatomy system).
    Returns default values for NA filling based on cancer type and task.
    """
    # Define defaults for each task and cancer combination
    config_map = {
        'casiteLaterality': {
            'bladder': {'CASITE': 'C672', 'LATERALITY': '0'},
            'breast': {'CASITE': 'C504', 'LATERALITY': '1'},
            'cervical': {'CASITE': 'C539', 'LATERALITY': '0'},
            'colorectal': {'CASITE': 'C209', 'LATERALITY': '0'},
            'esophageal': {'CASITE': 'C154', 'LATERALITY': '0'},
            'gastric': {'CASITE': 'C163', 'LATERALITY': '0'},
            'hematologic': {'CASITE': 'C421', 'LATERALITY': '0'},
            'laryngeal': {'CASITE': 'C320', 'LATERALITY': '0'},
            'liver': {'CASITE': 'C220', 'LATERALITY': '0'},
            'lung': {'CASITE': 'C341', 'LATERALITY': '1'},
            'nasopharyngeal': {'CASITE': 'C112', 'LATERALITY': '0'},
            'oral': {'CASITE': 'C060', 'LATERALITY': '2'},
            'ovarian': {'CASITE': 'C569', 'LATERALITY': '2'},
            'prostate': {'CASITE': 'C619', 'LATERALITY': '0'},
            'salivary_gland': {'CASITE': 'C079', 'LATERALITY': '2'},
            'uterus': {'CASITE': 'C541', 'LATERALITY': '0'},
        },
        'histology': {
            'bladder': {'HISTOLOGY': '8130'},
            'breast': {'HISTOLOGY': '8500'},
            'cervical': {'HISTOLOGY': '8077'},
            'colorectal': {'HISTOLOGY': '8140'},
            'esophageal': {'HISTOLOGY': '8070'},
            'gastric': {'HISTOLOGY': '8140'},
            'hematologic': {'HISTOLOGY': '9680'},
            'laryngeal': {'HISTOLOGY': '8070'},
            'liver': {'HISTOLOGY': '8170'},
            'lung': {'HISTOLOGY': '8140'},
            'nasopharyngeal': {'HISTOLOGY': '8072'},
            'oral': {'HISTOLOGY': '8070'},
            'ovarian': {'HISTOLOGY': '8461'},
            'prostate': {'HISTOLOGY': '8140'},
            'salivary_gland': {'HISTOLOGY': '8500'},
            'uterus': {'HISTOLOGY': '8380'},
        },
        'gradeP': {
            'bladder': {'GRADE_P': '9'},
            'breast': {'GRADE_P': '2'},
            'cervical': {'GRADE_P': 'X'},
            'colorectal': {'GRADE_P': '2'},
            'esophageal': {'GRADE_P': '9'},
            'gastric': {'GRADE_P': '9'},
            'hematologic': {'GRADE_P': '8'},
            'laryngeal': {'GRADE_P': '9'},
            'liver': {'GRADE_P': '9'},
            'lung': {'GRADE_P': '9'},
            'nasopharyngeal': {'GRADE_P': '9'},
            'oral': {'GRADE_P': '9'},
            'ovarian': {'GRADE_P': '9'},
            'prostate': {'GRADE_P': '9'},
            'salivary_gland': {'GRADE_P': 'B'},
            'uterus': {'GRADE_P': '9'},
        },
        'nodeExaminedNodePositive': {
            'bladder': {'NODE_EXAMINED': '00', 'NODE_POSITIVE': '98'},
            'breast': {'NODE_EXAMINED': '00', 'NODE_POSITIVE': '00'},
            'cervical': {'NODE_EXAMINED': '00', 'NODE_POSITIVE': '98'},
            'colorectal': {'NODE_EXAMINED': '00', 'NODE_POSITIVE': '98'},
            'esophageal': {'NODE_EXAMINED': '00', 'NODE_POSITIVE': '98'},
            'gastric': {'NODE_EXAMINED': '00', 'NODE_POSITIVE': '98'},
            'hematologic': {'NODE_EXAMINED': '99', 'NODE_POSITIVE': '99'},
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
            'bladder': {'PATH_T': 'X', 'PATH_N': 'X', 'PATH_M': 'B'},
            'breast': {'PATH_T': '02', 'PATH_N': '00', 'PATH_M': 'B'},
            'cervical': {'PATH_T': '8888', 'PATH_N': '888', 'PATH_M': '888'},
            'colorectal': {'PATH_T': 'X', 'PATH_N': 'X', 'PATH_M': 'B'},
            'esophageal': {'PATH_T': 'X', 'PATH_N': 'X', 'PATH_M': 'B'},
            'gastric': {'PATH_T': 'X', 'PATH_N': 'X', 'PATH_M': 'B'},
            'hematologic': {'PATH_T': '8888', 'PATH_N': '888', 'PATH_M': '888'},
            'laryngeal': {'PATH_T': 'X', 'PATH_N': 'X', 'PATH_M': 'B'},
            'liver': {'PATH_T': 'X', 'PATH_N': 'X', 'PATH_M': 'B'},
            'lung': {'PATH_T': 'X', 'PATH_N': 'X', 'PATH_M': 'B'},
            'nasopharyngeal': {'PATH_T': 'X', 'PATH_N': 'X', 'PATH_M': 'B'},
            'oral': {'PATH_T': 'X', 'PATH_N': 'X', 'PATH_M': 'B'},
            'ovarian': {'PATH_T': 'X', 'PATH_N': 'X', 'PATH_M': 'B'},
            'prostate': {'PATH_T': 'X', 'PATH_N': 'X', 'PATH_M': 'B'},
            'salivary_gland': {'PATH_T': 'X', 'PATH_N': 'X', 'PATH_M': 'B'},
            'uterus': {'PATH_T': 'X', 'PATH_N': 'X', 'PATH_M': 'B'},
        }
    }
    
    if task_name not in config_map:
        raise ValueError(f"Unknown task: {task_name}")
    if cancer_type not in config_map[task_name]:
        raise ValueError(f"Unknown cancer type: {cancer_type} for task {task_name}")
    
    return config_map[task_name][cancer_type]