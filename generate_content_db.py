
import json
import os
import re

# Paths
MEGA_PATH = 'MEGA_QUESTION_BANK_6_TO_10.json'
DATASET_DIR = 'Customizing-Large-Language-Models-for-NCERT-Textbooks-main/dataset'
SOCIAL_6_DIR = 'Customizing-Large-Language-Models-for-NCERT-Textbooks-main/6th Social'
OUTPUT_FILE = 'content_database.js'

def load_json(path):
    try:
        if os.path.exists(path):
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
    except Exception as e:
        print(f"Error loading {path}: {e}")
    return None

def parse_qa_txt(path):
    problems = []
    current_q = None
    current_a = None
    
    # Extract topic from filename
    filename = os.path.basename(path)
    topic = filename.replace(' Q-A.txt', '').replace('Chapter ', '')
    topic = re.sub(r'^\d+\s*-\s*', '', topic)
    
    try:
        with open(path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
            for line in lines:
                line = line.strip()
                if not line: continue
                
                q_match = re.match(r'^(\d+\.\s*)?Q:\s*(.*)', line, re.IGNORECASE)
                if q_match:
                    if current_q and current_a:
                        problems.append({"question": current_q, "answer": current_a, "topic": topic})
                    current_q = q_match.group(2)
                    current_a = None
                    continue
                
                a_match = re.match(r'^(\d+\.\s*)?A:\s*(.*)', line, re.IGNORECASE)
                if a_match:
                    current_a = a_match.group(2)
                    continue
                
                if current_a is not None:
                    current_a += " " + line
                elif current_q is not None:
                    current_q += " " + line
            
            if current_q and current_a:
                problems.append({"question": current_q, "answer": current_a, "topic": topic})
                
    except Exception as e:
        print(f"Error parsing {path}: {e}")
        
    return problems

def main():
    print("Generating Enhanced Content Database...")
    
    final_db = {
        "mathematics": {
            "class_6": {
                "topics": ["Knowing Our Numbers", "Whole Numbers", "Playing with Numbers", "Integers", "Fractions", "Decimals"],
                "problems": [
                    {
                        "id": "m6_mcq_1",
                        "topic": "Knowing Our Numbers",
                        "difficulty": 1,
                        "question": "What is the successor of 999,999?",
                        "options": ["A) 1,000,000", "B) 999,998", "C) 1,000,001", "D) 900,000"],
                        "correct_answer": "A",
                        "answer": "1,000,000",
                        "type": "MCQ"
                    }
                ]
            }
        },
        "science": {},
        "social_studies": {},
        "english": {},
        "hindi": {}
    }

    # 1. Load Class 6 Science from MEGA
    mega_data = load_json(MEGA_PATH)
    if mega_data and '6' in mega_data and 'Science' in mega_data['6']:
        print("Loading Class 6 Science (MEGA)...")
        science_questions = mega_data['6']['Science']
        topics = list(set(q.get('chapter', 'General') for q in science_questions))
        problems = []
        for i, q in enumerate(science_questions):
            problems.append({
                "id": f"s6_{i}",
                "topic": q.get('chapter', 'General'),
                "difficulty": 1,
                "question": q.get('question'),
                "answer": q.get('answer', 'Refer to textbook'),
                "type": "QA",
                "options": []
            })
        final_db["science"]["class_6"] = {"topics": sorted(topics), "problems": problems}

    # 2. Load Class 10 Social Studies (All TXT + JSON)
    print("Loading Class 10 Social Studies (Dataset)...")
    sst_10_problems = []
    sst_10_topics = set()
    
    # Process TXT files
    if os.path.exists(DATASET_DIR):
        for file in os.listdir(DATASET_DIR):
            if file.endswith('Q-A.txt'):
                file_path = os.path.join(DATASET_DIR, file)
                parsed = parse_qa_txt(file_path)
                for i, p in enumerate(parsed):
                    p['id'] = f"sst10_txt_{file[:3]}_{i}"
                    p['difficulty'] = 1
                    p['type'] = "QA"
                    p['options'] = []
                    sst_10_problems.append(p)
                    sst_10_topics.add(p['topic'])
                    
    # Process civics_qa.json
    civics_json_path = os.path.join(DATASET_DIR, 'civics_qa.json')
    civics_json = load_json(civics_json_path)
    if civics_json:
        for i, q in enumerate(civics_json):
            sst_10_problems.append({
                "id": f"sst10_json_{i}",
                "topic": "Civics",
                "difficulty": 1,
                "question": q.get('question'),
                "answer": q.get('answer'),
                "type": "QA",
                "options": []
            })
            sst_10_topics.add("Civics")
            
    # Add a few manual MCQs for demonstration
    sst_10_problems.append({
        "id": "sst10_mcq_1",
        "topic": "Power Sharing",
        "difficulty": 1,
        "question": "In which city is the headquarters of the European Union located?",
        "options": ["A) Paris", "B) Brussels", "C) Berlin", "D) Rome"],
        "correct_answer": "B",
        "answer": "Brussels",
        "type": "MCQ"
    })
    sst_10_topics.add("Power Sharing")

    final_db["social_studies"]["class_10"] = {
        "topics": sorted(list(sst_10_topics)),
        "problems": sst_10_problems
    }

    # 3. Class 6 Social Studies
    if os.path.exists(SOCIAL_6_DIR):
        print("Scanning Class 6 Social (Directories)...")
        social_topics = [d for d in os.listdir(SOCIAL_6_DIR) if os.path.isdir(os.path.join(SOCIAL_6_DIR, d))]
        final_db["social_studies"]["class_6"] = {
            "topics": sorted(social_topics),
            "problems": [] 
        }

    # 4. Empty Placeholders for stability
    for subj in ["english", "hindi"]:
        final_db[subj]["class_6"] = {"topics": ["General"], "problems": []}

    # Transform for UI (CLASS_DATA_MAPPING)
    ui_mapping = {}
    subj_map = {
        'mathematics': 'Mathematics',
        'science': 'Science',
        'social_studies': 'Social Studies',
        'english': 'English',
        'hindi': 'Hindi'
    }

    for subj_key, class_obj in final_db.items():
        ui_subj_name = subj_map.get(subj_key, subj_key.capitalize())
        for cls_key, data in class_obj.items():
            try:
                grade = int(cls_key.split('_')[1])
            except:
                continue
            if grade not in ui_mapping:
                ui_mapping[grade] = { "subjects": [], "topics": {} }
            if ui_subj_name not in ui_mapping[grade]["subjects"]:
                ui_mapping[grade]["subjects"].append(ui_subj_name)
            ui_mapping[grade]["topics"][ui_subj_name] = data.get("topics", [])

    # Generate JS File
    js_content = f"window.CONTENT_DATABASE = {json.dumps(final_db, indent=2)};\n\n"
    js_content += f"window.CLASS_DATA_MAPPING = {json.dumps(ui_mapping, indent=2)};"
    
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        f.write(js_content)
    
    print(f"Successfully generated {OUTPUT_FILE}")

if __name__ == "__main__":
    main()
