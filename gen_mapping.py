import json

def generate_mapping():
    with open('complete_subjects_database.json', 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    mapping = {}
    key_map = {
        'mathematics': 'Mathematics',
        'science': 'Science',
        'english': 'English',
        'social_studies': 'Social Studies',
        'hindi': 'Hindi'
    }
    
    for i in range(6, 11):
        class_key = str(i)
        mapping[class_key] = {
            'subjects': [],
            'topics': {}
        }
        for subj_key, subj_val in data['subjects'].items():
            ui_subj = key_map.get(subj_key)
            class_topic_key = f'class_{i}'
            if class_topic_key in subj_val['topics']:
                if ui_subj not in mapping[class_key]['subjects']:
                    mapping[class_key]['subjects'].append(ui_subj)
                mapping[class_key]['topics'][ui_subj] = subj_val['topics'][class_topic_key]
                
    return mapping

if __name__ == "__main__":
    mapping = generate_mapping()
    with open('mapping_output.txt', 'w', encoding='utf-8') as f:
        f.write("window.CLASS_DATA_MAPPING = ")
        f.write(json.dumps(mapping, indent=2, ensure_ascii=False))
        f.write(";")
