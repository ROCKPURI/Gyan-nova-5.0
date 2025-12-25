# -*- coding: utf-8 -*-
"""
Combine ALL Question Sources
- AceNCERT data (96 questions)
- converted.json (hundreds of questions)
- Create MEGA question bank for classes 6-10
"""

import json
import sys
import io

# Fix encoding for Windows console
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

def load_acencert_data():
    """Load the merged AceNCERT data"""
    try:
        with open('complete_class_9_10_questions.json', 'r', encoding='utf-8') as f:
            return json.load(f)
    except:
        return {"9": {}, "10": {}}

def load_converted_data():
    """Load converted.json with classes 6-10"""
    try:
        with open('converted.json', 'r', encoding='utf-8') as f:
            return json.load(f)
    except:
        return None

def extract_questions_from_converted(data):
    """Extract all questions from converted.json structure"""
    all_questions = {}
    
    if 'classes' not in data:
        return all_questions
    
    for class_data in data['classes']:
        grade = str(class_data.get('grade', ''))
        
        if grade not in ['6', '7', '8', '9', '10']:
            continue
        
        if grade not in all_questions:
            all_questions[grade] = {'Science': []}
        
        # Extract from chapters
        for chapter in class_data.get('chapters', []):
            chapter_title = chapter.get('title', 'Unknown Chapter')
            
            # NCERT exercises
            for q in chapter.get('ncert_exercises', []):
                all_questions[grade]['Science'].append({
                    'question': q,
                    'chapter': chapter_title,
                    'type': 'NCERT Exercise',
                    'source': 'converted.json'
                })
            
            # In-text questions
            for q in chapter.get('intext_questions', []):
                all_questions[grade]['Science'].append({
                    'question': q,
                    'chapter': chapter_title,
                    'type': 'In-text Question',
                    'source': 'converted.json'
                })
            
            # Regular questions
            for q in chapter.get('questions', []):
                all_questions[grade]['Science'].append({
                    'question': q,
                    'chapter': chapter_title,
                    'type': 'Practice Question',
                    'source': 'converted.json'
                })
    
    return all_questions

def merge_all_data():
    """Merge all question sources"""
    
    print("""
╔════════════════════════════════════════════════════════════╗
║   MEGA Question Bank Builder                               ║
║   Combining ALL Sources for Classes 6-10                   ║
╚════════════════════════════════════════════════════════════╝
    """)
    
    # Load AceNCERT data (classes 9-10)
    print("\n📖 Loading AceNCERT data...")
    acencert_data = load_acencert_data()
    acencert_count = sum(
        len(subjects.get(subj, [])) if isinstance(subjects.get(subj), list) 
        else len(subjects.get(subj, {}).get('questions', []))
        for grade in acencert_data.values()
        for subj, subjects in [(s, grade) for s in grade.keys()]
    )
    print(f"   ✅ Loaded {acencert_count} questions from AceNCERT")
    
    # Load converted.json (classes 6-10)
    print("\n📖 Loading converted.json...")
    converted_data = load_converted_data()
    
    if converted_data:
        converted_questions = extract_questions_from_converted(converted_data)
        converted_count = sum(len(q) for grade in converted_questions.values() for q in grade.values())
        print(f"   ✅ Loaded {converted_count} questions from converted.json")
    else:
        converted_questions = {}
        converted_count = 0
        print("   ⚠️  converted.json not found")
    
    # Merge everything
    print("\n🔗 Merging all data...")
    mega_bank = {
        "6": {},
        "7": {},
        "8": {},
        "9": {},
        "10": {}
    }
    
    # Add converted.json questions (classes 6-10)
    for grade in converted_questions:
        if grade in mega_bank:
            for subject, questions in converted_questions[grade].items():
                if subject not in mega_bank[grade]:
                    mega_bank[grade][subject] = []
                mega_bank[grade][subject].extend(questions)
    
    # Add AceNCERT questions (classes 9-10)
    for grade in ['9', '10']:
        if grade in acencert_data:
            for subject, data in acencert_data[grade].items():
                if subject not in mega_bank[grade]:
                    mega_bank[grade][subject] = []
                
                # Handle different data formats
                if isinstance(data, list):
                    for item in data:
                        mega_bank[grade][subject].append({
                            'question': item.get('question', ''),
                            'answer': item.get('answer', ''),
                            'chapter': item.get('chapter', ''),
                            'type': 'AceNCERT',
                            'source': 'AceNCERT'
                        })
                elif isinstance(data, dict) and 'questions' in data:
                    for item in data['questions']:
                        mega_bank[grade][subject].append({
                            'question': item.get('question', ''),
                            'answer': item.get('answer', ''),
                            'chapter': item.get('chapter', ''),
                            'type': 'AceNCERT',
                            'source': 'AceNCERT'
                        })
    
    # Save mega bank
    output_file = 'MEGA_QUESTION_BANK_6_TO_10.json'
    print(f"\n💾 Saving to: {output_file}")
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(mega_bank, f, indent=2, ensure_ascii=False)
    
    print("✅ Saved successfully!")
    
    # Print detailed summary
    print("\n" + "="*60)
    print("📊 MEGA QUESTION BANK SUMMARY")
    print("="*60)
    
    total_questions = 0
    
    for grade in sorted(mega_bank.keys()):
        subjects = mega_bank[grade]
        if subjects:
            print(f"\n📚 Class {grade}:")
            grade_total = 0
            for subject in sorted(subjects.keys()):
                count = len(subjects[subject])
                grade_total += count
                print(f"   • {subject}: {count} questions")
            print(f"   📊 Class {grade} Total: {grade_total} questions")
            total_questions += grade_total
    
    print(f"\n🎯 GRAND TOTAL: {total_questions} QUESTIONS!")
    print(f"📁 Output File: {output_file}")
    print("\n" + "="*60)
    print("✅ MEGA QUESTION BANK CREATED SUCCESSFULLY!")
    print("="*60)
    
    return output_file

if __name__ == "__main__":
    merge_all_data()
