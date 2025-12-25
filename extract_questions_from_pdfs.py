"""
Extract Questions from NCERT PDFs (Classes 6-8)
Combines with existing Class 9-10 data to create complete 6-10 database
"""

import json
import os
import re
import pdfplumber
from pathlib import Path

class NCERTQuestionExtractor:
    """Extract questions from NCERT PDFs"""
    
    def __init__(self, output_dir="extracted_questions"):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        
    def extract_from_pdf(self, pdf_path, grade, subject):
        """
        Extract questions from a single PDF
        
        Args:
            pdf_path: Path to PDF file
            grade: Class number (6, 7, or 8)
            subject: Subject name (Math, Science, etc.)
        """
        print(f"\n📖 Processing: {pdf_path}")
        print(f"   Class: {grade}, Subject: {subject}")
        
        questions = []
        
        try:
            with pdfplumber.open(pdf_path) as pdf:
                total_pages = len(pdf.pages)
                print(f"   Total pages: {total_pages}")
                
                for page_num, page in enumerate(pdf.pages, start=1):
                    text = page.extract_text()
                    if text:
                        # Extract questions from this page
                        page_questions = self.extract_questions_from_text(
                            text, page_num, grade, subject
                        )
                        questions.extend(page_questions)
                    
                    if page_num % 10 == 0:
                        print(f"   Processed {page_num}/{total_pages} pages...")
        
        except Exception as e:
            print(f"   ❌ Error: {e}")
            return []
        
        print(f"   ✅ Extracted {len(questions)} questions")
        return questions
    
    def extract_questions_from_text(self, text, page_num, grade, subject):
        """Extract questions from text using pattern matching"""
        questions = []
        
        # Pattern 1: Numbered questions (1., 2., Q1., etc.)
        # Common in NCERT exercise sections
        pattern1 = r'(?:^|\n)\s*(?:Q\.?\s*)?(\d+)[\.\)]\s*(.+?)(?=(?:\n\s*(?:Q\.?\s*)?\d+[\.\)]|\n\n|$))'
        matches1 = re.finditer(pattern1, text, re.MULTILINE | re.DOTALL)
        
        for match in matches1:
            question_num = match.group(1)
            question_text = match.group(2).strip()
            
            # Clean up the question text
            question_text = self.clean_question_text(question_text)
            
            # Only keep if it looks like a real question
            if self.is_valid_question(question_text):
                questions.append({
                    "question_number": question_num,
                    "question": question_text,
                    "page": page_num,
                    "grade": grade,
                    "subject": subject,
                    "type": "exercise"
                })
        
        # Pattern 2: Questions with question marks
        pattern2 = r'([A-Z][^.!?]*\?)'
        matches2 = re.finditer(pattern2, text)
        
        for match in matches2:
            question_text = match.group(1).strip()
            question_text = self.clean_question_text(question_text)
            
            if self.is_valid_question(question_text) and len(question_text) > 20:
                # Avoid duplicates
                if not any(q['question'] == question_text for q in questions):
                    questions.append({
                        "question": question_text,
                        "page": page_num,
                        "grade": grade,
                        "subject": subject,
                        "type": "intext"
                    })
        
        return questions
    
    def clean_question_text(self, text):
        """Clean and normalize question text"""
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        # Remove page numbers and headers
        text = re.sub(r'\b\d{1,3}\b\s*$', '', text)
        # Remove common artifacts
        text = text.replace('NCERT', '').replace('ncert', '')
        return text.strip()
    
    def is_valid_question(self, text):
        """Check if text is a valid question"""
        if len(text) < 10:
            return False
        
        # Must contain question indicators
        question_indicators = ['?', 'what', 'why', 'how', 'when', 'where', 'which', 
                              'explain', 'describe', 'define', 'calculate', 'find',
                              'name', 'give', 'state', 'write', 'draw', 'show']
        
        text_lower = text.lower()
        return any(indicator in text_lower for indicator in question_indicators)
    
    def process_all_pdfs(self, pdf_directory):
        """
        Process all PDFs in a directory
        
        Expected naming: NCERT-Class-6-Math.pdf, NCERT-Class-7-Science.pdf, etc.
        """
        print("\n🔍 Searching for NCERT PDFs...")
        
        pdf_files = list(Path(pdf_directory).glob("*.pdf"))
        print(f"Found {len(pdf_files)} PDF files")
        
        all_questions = []
        
        for pdf_file in pdf_files:
            # Try to extract class and subject from filename
            filename = pdf_file.stem
            
            # Pattern: Class-6-Math, Class-7-Science, etc.
            match = re.search(r'[Cc]lass[-_\s]*([6-8])[-_\s]*(.+)', filename)
            
            if match:
                grade = int(match.group(1))
                subject = match.group(2).strip()
                
                questions = self.extract_from_pdf(str(pdf_file), grade, subject)
                all_questions.extend(questions)
            else:
                print(f"⚠️  Skipping {filename} - couldn't determine class/subject")
        
        return all_questions
    
    def save_questions(self, questions, output_file="questions_class_6_to_8.json"):
        """Save extracted questions to JSON"""
        output_path = os.path.join(self.output_dir, output_file)
        
        # Organize by class and subject
        organized = {}
        for q in questions:
            grade = q['grade']
            subject = q['subject']
            
            if grade not in organized:
                organized[grade] = {}
            if subject not in organized[grade]:
                organized[grade][subject] = []
            
            organized[grade][subject].append(q)
        
        # Save
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(organized, f, indent=2, ensure_ascii=False)
        
        print(f"\n💾 Saved to: {output_path}")
        
        # Print summary
        print("\n📊 Summary:")
        for grade in sorted(organized.keys()):
            print(f"\n   Class {grade}:")
            for subject in organized[grade]:
                count = len(organized[grade][subject])
                print(f"      {subject}: {count} questions")
        
        return output_path
    
    def merge_with_existing_data(self, extracted_file, existing_file, output_file="complete_6_to_10.json"):
        """
        Merge extracted 6-8 data with existing 9-10 data
        
        Args:
            extracted_file: JSON file with classes 6-8
            existing_file: JSON file with classes 9-10
            output_file: Output file for merged data
        """
        print("\n🔗 Merging data...")
        
        # Load extracted data (6-8)
        with open(extracted_file, 'r', encoding='utf-8') as f:
            data_6_8 = json.load(f)
        
        # Load existing data (9-10)
        with open(existing_file, 'r', encoding='utf-8') as f:
            data_9_10 = json.load(f)
        
        # Merge
        merged = data_6_8.copy()
        
        # Add 9-10 data
        if isinstance(data_9_10, dict):
            for grade in data_9_10:
                merged[grade] = data_9_10[grade]
        
        # Save merged data
        output_path = os.path.join(self.output_dir, output_file)
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(merged, f, indent=2, ensure_ascii=False)
        
        print(f"✅ Merged data saved to: {output_path}")
        print(f"\n📊 Complete database now has classes: {sorted(merged.keys())}")
        
        return output_path


def main():
    """Main function"""
    print("""
╔════════════════════════════════════════════════════════════╗
║   NCERT Question Extractor - Classes 6-8                  ║
║   Extracts questions from PDFs and merges with 9-10 data  ║
╚════════════════════════════════════════════════════════════╝
    """)
    
    extractor = NCERTQuestionExtractor()
    
    # Get PDF directory
    print("\nWhere are your NCERT PDFs for classes 6-8?")
    pdf_dir = input("PDF directory path (or press Enter for current directory): ").strip()
    if not pdf_dir:
        pdf_dir = "."
    
    # Extract questions from PDFs
    print("\n" + "="*60)
    print("STEP 1: Extracting questions from PDFs")
    print("="*60)
    
    questions = extractor.process_all_pdfs(pdf_dir)
    
    if not questions:
        print("\n❌ No questions extracted. Please check:")
        print("   1. PDF files are in the correct directory")
        print("   2. Filenames contain 'Class-6', 'Class-7', or 'Class-8'")
        return
    
    # Save extracted questions
    print("\n" + "="*60)
    print("STEP 2: Saving extracted questions")
    print("="*60)
    
    extracted_file = extractor.save_questions(questions)
    
    # Merge with existing 9-10 data
    print("\n" + "="*60)
    print("STEP 3: Merge with existing Class 9-10 data")
    print("="*60)
    
    existing_file = input("\nPath to your Class 9-10 JSON file (or press Enter to skip): ").strip()
    
    if existing_file and os.path.exists(existing_file):
        merged_file = extractor.merge_with_existing_data(extracted_file, existing_file)
        print(f"\n🎉 SUCCESS! Complete 6-10 database created: {merged_file}")
    else:
        print(f"\n✅ Extracted questions saved: {extracted_file}")
        print("   (You can merge with 9-10 data later)")
    
    print("\n" + "="*60)
    print("✅ Process complete!")
    print("="*60)


if __name__ == "__main__":
    main()
