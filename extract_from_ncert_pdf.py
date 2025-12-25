# -*- coding: utf-8 -*-
"""
Extract Questions from NCERT PDF (Classes 6-8) using RAG
No AI needed - pure extraction!
"""

import json
import sys
import io
import re
import pdfplumber

# Fix encoding
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

def extract_questions_from_pdf(pdf_path):
    """Extract all questions from NCERT PDF"""
    
    print(f"\n📖 Processing PDF: {pdf_path}")
    
    all_questions = {
        "6": [],
        "7": [],
        "8": []
    }
    
    current_class = None
    current_chapter = None
    
    try:
        with pdfplumber.open(pdf_path) as pdf:
            total_pages = len(pdf.pages)
            print(f"   Total pages: {total_pages}")
            
            for page_num, page in enumerate(pdf.pages, start=1):
                text = page.extract_text()
                
                if not text:
                    continue
                
                # Detect class number
                class_match = re.search(r'[Cc]lass\s*([6-8])', text)
                if class_match:
                    current_class = class_match.group(1)
                
                # Detect chapter
                chapter_match = re.search(r'[Cc]hapter\s*\d+[:\s]*(.+?)(?:\n|$)', text)
                if chapter_match:
                    current_chapter = chapter_match.group(1).strip()
                
                # Extract questions
                questions = extract_questions_from_text(text, page_num, current_class, current_chapter)
                
                if current_class and current_class in all_questions:
                    all_questions[current_class].extend(questions)
                
                if page_num % 50 == 0:
                    print(f"   Processed {page_num}/{total_pages} pages...")
    
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return all_questions
    
    # Count total
    total = sum(len(q) for q in all_questions.values())
    print(f"\n   ✅ Extracted {total} questions total")
    
    return all_questions

def extract_questions_from_text(text, page_num, current_class, current_chapter):
    """Extract questions using multiple patterns"""
    questions = []
    
    # Pattern 1: Numbered questions (Q1., 1., Question 1, etc.)
    pattern1 = r'(?:^|\n)\s*(?:Q(?:uestion)?\.?\s*)?(\d+)[\.\)]\s*(.+?)(?=(?:\n\s*(?:Q(?:uestion)?\.?\s*)?\d+[\.\)]|\n\n|$))'
    matches1 = re.finditer(pattern1, text, re.MULTILINE | re.DOTALL)
    
    for match in matches1:
        q_num = match.group(1)
        q_text = match.group(2).strip()
        q_text = clean_text(q_text)
        
        if is_valid_question(q_text):
            questions.append({
                'question_number': q_num,
                'question': q_text,
                'page': page_num,
                'class': current_class or 'Unknown',
                'chapter': current_chapter or 'Unknown',
                'type': 'Exercise'
            })
    
    # Pattern 2: Questions with question marks
    pattern2 = r'([A-Z][^.!?]{10,200}\?)'
    matches2 = re.finditer(pattern2, text)
    
    for match in matches2:
        q_text = match.group(1).strip()
        q_text = clean_text(q_text)
        
        if is_valid_question(q_text) and len(q_text) > 15:
            # Avoid duplicates
            if not any(q['question'] == q_text for q in questions):
                questions.append({
                    'question': q_text,
                    'page': page_num,
                    'class': current_class or 'Unknown',
                    'chapter': current_chapter or 'Unknown',
                    'type': 'In-text'
                })
    
    # Pattern 3: "Fill in the blanks", "True/False", etc.
    special_patterns = [
        r'Fill in the blanks?[:\s]*(.+?)(?=\n\n|$)',
        r'True or False[:\s]*(.+?)(?=\n\n|$)',
        r'Match the following[:\s]*(.+?)(?=\n\n|$)',
        r'Choose the correct answer[:\s]*(.+?)(?=\n\n|$)'
    ]
    
    for pattern in special_patterns:
        matches = re.finditer(pattern, text, re.IGNORECASE | re.DOTALL)
        for match in matches:
            q_text = match.group(0).strip()
            q_text = clean_text(q_text)
            
            if len(q_text) > 20 and len(q_text) < 500:
                questions.append({
                    'question': q_text,
                    'page': page_num,
                    'class': current_class or 'Unknown',
                    'chapter': current_chapter or 'Unknown',
                    'type': 'Special'
                })
    
    return questions

def clean_text(text):
    """Clean and normalize text"""
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text)
    # Remove page numbers
    text = re.sub(r'\b\d{1,3}\b\s*$', '', text)
    # Remove common artifacts
    text = text.replace('NCERT', '').replace('ncert', '')
    return text.strip()

def is_valid_question(text):
    """Check if text is a valid question"""
    if len(text) < 10 or len(text) > 1000:
        return False
    
    # Question indicators
    indicators = [
        '?', 'what', 'why', 'how', 'when', 'where', 'which',
        'explain', 'describe', 'define', 'calculate', 'find',
        'name', 'give', 'state', 'write', 'draw', 'show',
        'differentiate', 'compare', 'list', 'identify'
    ]
    
    text_lower = text.lower()
    return any(ind in text_lower for ind in indicators)

def main():
    """Main function"""
    
    print("""
╔════════════════════════════════════════════════════════════╗
║   NCERT Question Extractor (Classes 6-8)                  ║
║   Using RAG - No AI Model Required!                       ║
╚════════════════════════════════════════════════════════════╝
    """)
    
    pdf_file = "NCERT_Class_6_8.pdf"
    
    print(f"\n🔍 Looking for: {pdf_file}")
    
    # Extract questions
    print("\n" + "="*60)
    print("EXTRACTING QUESTIONS FROM PDF")
    print("="*60)
    
    questions = extract_questions_from_pdf(pdf_file)
    
    # Save to JSON
    output_file = "extracted_questions_class_6_8.json"
    
    print(f"\n💾 Saving to: {output_file}")
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(questions, f, indent=2, ensure_ascii=False)
    
    print("✅ Saved successfully!")
    
    # Print summary
    print("\n" + "="*60)
    print("📊 EXTRACTION SUMMARY")
    print("="*60)
    
    total = 0
    for class_num in sorted(questions.keys()):
        count = len(questions[class_num])
        total += count
        print(f"\n📚 Class {class_num}: {count} questions")
        
        # Show sample
        if count > 0:
            print(f"   Sample: {questions[class_num][0]['question'][:80]}...")
    
    print(f"\n🎯 Total Extracted: {total} questions")
    print(f"📁 Output File: {output_file}")
    
    # Now merge with existing mega bank
    print("\n" + "="*60)
    print("MERGING WITH EXISTING QUESTION BANK")
    print("="*60)
    
    try:
        with open('MEGA_QUESTION_BANK_6_TO_10.json', 'r', encoding='utf-8') as f:
            mega_bank = json.load(f)
        
        # Add extracted questions
        for class_num in questions:
            if class_num in mega_bank:
                if 'Science (Extracted)' not in mega_bank[class_num]:
                    mega_bank[class_num]['Science (Extracted)'] = []
                mega_bank[class_num]['Science (Extracted)'].extend(questions[class_num])
        
        # Save updated mega bank
        with open('MEGA_QUESTION_BANK_6_TO_10.json', 'w', encoding='utf-8') as f:
            json.dump(mega_bank, f, indent=2, ensure_ascii=False)
        
        print("✅ Merged with MEGA_QUESTION_BANK_6_TO_10.json")
        
        # New total
        new_total = sum(
            len(subjects[subj]) 
            for grade in mega_bank.values() 
            for subj in subjects 
            for subjects in [grade]
        )
        print(f"\n🎉 NEW TOTAL: {new_total}+ questions in mega bank!")
        
    except Exception as e:
        print(f"⚠️  Could not merge: {e}")
    
    print("\n" + "="*60)
    print("✅ EXTRACTION COMPLETE!")
    print("="*60)

if __name__ == "__main__":
    main()
