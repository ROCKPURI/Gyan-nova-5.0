# -*- coding: utf-8 -*-
"""
FAST PDF to JSON Question Extractor
Extracts text and creates question JSON quickly
"""

import json
import sys
import io
import re
import pdfplumber

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

print("Starting PDF extraction...")

pdf_path = "NCERT_Class_6_8.pdf"
output_json = "PDF_EXTRACTED_QUESTIONS.json"

questions_db = {
    "6": {"Science": [], "Math": [], "Social Science": [], "English": [], "Hindi": []},
    "7": {"Science": [], "Math": [], "Social Science": [], "English": [], "Hindi": []},
    "8": {"Science": [], "Math": [], "Social Science": [], "English": [], "Hindi": []}
}

current_class = "6"
current_subject = "Science"
question_count = 0

print(f"Opening PDF: {pdf_path}")

try:
    with pdfplumber.open(pdf_path) as pdf:
        total_pages = len(pdf.pages)
        print(f"Total pages: {total_pages}")
        
        for page_num, page in enumerate(pdf.pages, start=1):
            text = page.extract_text()
            
            if not text:
                continue
            
            # Detect class
            if re.search(r'[Cc]lass\s*6', text):
                current_class = "6"
            elif re.search(r'[Cc]lass\s*7', text):
                current_class = "7"
            elif re.search(r'[Cc]lass\s*8', text):
                current_class = "8"
            
            # Detect subject
            text_lower = text.lower()
            if 'science' in text_lower or 'physics' in text_lower or 'chemistry' in text_lower or 'biology' in text_lower:
                current_subject = "Science"
            elif 'math' in text_lower or 'algebra' in text_lower or 'geometry' in text_lower:
                current_subject = "Math"
            elif 'history' in text_lower or 'geography' in text_lower or 'civics' in text_lower:
                current_subject = "Social Science"
            elif 'english' in text_lower:
                current_subject = "English"
            elif 'hindi' in text_lower:
                current_subject = "Hindi"
            
            # Extract questions - Pattern 1: Numbered
            pattern1 = r'(?:^|\n)\s*(?:Q\.?\s*)?(\d+)[\.\)]\s*([^\n]{15,300})'
            for match in re.finditer(pattern1, text, re.MULTILINE):
                q_text = match.group(2).strip()
                
                # Check if it's a question
                if any(word in q_text.lower() for word in ['what', 'why', 'how', 'explain', 'define', 'describe', '?']):
                    questions_db[current_class][current_subject].append({
                        "question": q_text,
                        "page": page_num,
                        "type": "Exercise"
                    })
                    question_count += 1
            
            # Pattern 2: Questions with ?
            pattern2 = r'([A-Z][^.!?]{15,200}\?)'
            for match in re.finditer(pattern2, text):
                q_text = match.group(1).strip()
                
                # Avoid duplicates
                existing = [q['question'] for q in questions_db[current_class][current_subject]]
                if q_text not in existing:
                    questions_db[current_class][current_subject].append({
                        "question": q_text,
                        "page": page_num,
                        "type": "In-text"
                    })
                    question_count += 1
            
            if page_num % 100 == 0:
                print(f"Processed {page_num}/{total_pages} pages, found {question_count} questions...")

except Exception as e:
    print(f"Error: {e}")

# Save to JSON
print(f"\nSaving {question_count} questions to {output_json}...")

with open(output_json, 'w', encoding='utf-8') as f:
    json.dump(questions_db, f, indent=2, ensure_ascii=False)

print(f"✅ DONE! Saved {question_count} questions")

# Print summary
print("\n" + "="*60)
print("SUMMARY")
print("="*60)
for class_num in sorted(questions_db.keys()):
    print(f"\nClass {class_num}:")
    for subject in questions_db[class_num]:
        count = len(questions_db[class_num][subject])
        if count > 0:
            print(f"  {subject}: {count} questions")

print(f"\nTotal: {question_count} questions")
print(f"Output: {output_json}")
print("="*60)
