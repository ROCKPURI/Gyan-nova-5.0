# -*- coding: utf-8 -*-
"""
Merge ALL AceNCERT JSON files for Classes 9-10
Organizes questions and answers by class and subject
"""

import json
import sys
import io

# Fix encoding for Windows console
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
import os
from pathlib import Path

def merge_acencert_data():
    """Merge all AceNCERT JSON files into organized structure"""
    
    print("""
╔════════════════════════════════════════════════════════════╗
║   Merging AceNCERT Data - Classes 9-10                    ║
║   All Subjects with Questions & Answers                   ║
╚════════════════════════════════════════════════════════════╝
    """)
    
    # Input directory
    input_dir = "acencert_data"
    
    if not os.path.exists(input_dir):
        print(f"❌ Error: Directory '{input_dir}' not found!")
        return
    
    # Get all JSON files
    json_files = list(Path(input_dir).glob("*.json"))
    print(f"\n📁 Found {len(json_files)} JSON files")
    
    # Organized data structure
    organized_data = {
        "9": {},
        "10": {}
    }
    
    # Subject mapping
    subject_map = {
        "biology": "Science (Biology)",
        "chemistry": "Science (Chemistry)",
        "physics": "Science (Physics)",
        "mathematics": "Mathematics",
        "geography": "Social Science (Geography)",
        "history": "Social Science (History)",
        "civics": "Social Science (Civics)",
        "economics": "Social Science (Economics)",
        "political_science": "Social Science (Political Science)",
        "english": "English",
        "english_communicative": "English (Communicative)"
    }
    
    total_questions = 0
    
    # Process each file
    for json_file in json_files:
        filename = json_file.stem  # e.g., "biology9", "mathematics10"
        
        # Extract subject and class
        for subject_key in subject_map.keys():
            if filename.startswith(subject_key):
                # Extract class number
                class_num = filename.replace(subject_key, "").replace("_", "")
                
                if class_num in ["9", "10"]:
                    subject_name = subject_map[subject_key]
                    
                    print(f"\n📖 Processing: {filename}.json")
                    print(f"   Class: {class_num}, Subject: {subject_name}")
                    
                    # Load JSON data
                    try:
                        with open(json_file, 'r', encoding='utf-8') as f:
                            data = json.load(f)
                        
                        # Count questions
                        if isinstance(data, list):
                            question_count = len(data)
                        elif isinstance(data, dict):
                            question_count = len(data.get('questions', []))
                        else:
                            question_count = 0
                        
                        print(f"   ✅ Loaded {question_count} questions")
                        total_questions += question_count
                        
                        # Add to organized structure
                        organized_data[class_num][subject_name] = data
                        
                    except Exception as e:
                        print(f"   ❌ Error: {e}")
                
                break
    
    # Save organized data
    output_file = "complete_class_9_10_questions.json"
    
    print(f"\n💾 Saving organized data to: {output_file}")
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(organized_data, f, indent=2, ensure_ascii=False)
    
    print(f"✅ Saved successfully!")
    
    # Print summary
    print("\n" + "="*60)
    print("📊 SUMMARY")
    print("="*60)
    
    for class_num in sorted(organized_data.keys()):
        print(f"\n📚 Class {class_num}:")
        subjects = organized_data[class_num]
        for subject in sorted(subjects.keys()):
            data = subjects[subject]
            if isinstance(data, list):
                count = len(data)
            elif isinstance(data, dict):
                count = len(data.get('questions', []))
            else:
                count = 0
            print(f"   • {subject}: {count} questions")
    
    print(f"\n🎯 Total Questions: {total_questions}")
    print(f"📁 Output File: {output_file}")
    print("\n" + "="*60)
    print("✅ ALL DATA MERGED SUCCESSFULLY!")
    print("="*60)
    
    return output_file


if __name__ == "__main__":
    merge_acencert_data()
