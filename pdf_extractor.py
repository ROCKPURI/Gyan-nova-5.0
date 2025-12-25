"""
PDF Text Extractor for NCERT PDFs
Extracts text from PDFs and saves it for use with Gemma AI
"""

import fitz  # PyMuPDF
import json
import os
from pathlib import Path


class NCERTExtractor:
    def __init__(self, pdf_path):
        self.pdf_path = pdf_path
        self.extracted_data = {}
    
    def extract_text_from_pdf(self, start_page=0, end_page=None):
        """
        Extract text from PDF pages
        
        Args:
            start_page: Starting page number (0-indexed)
            end_page: Ending page number (None = all pages)
        
        Returns:
            Dictionary with page numbers and text content
        """
        try:
            doc = fitz.open(self.pdf_path)
            total_pages = len(doc)
            
            if end_page is None:
                end_page = total_pages
            
            print(f"📚 Extracting from {self.pdf_path}")
            print(f"📄 Total pages: {total_pages}")
            print(f"🔍 Processing pages {start_page} to {end_page}")
            
            extracted_text = {}
            
            for page_num in range(start_page, min(end_page, total_pages)):
                page = doc[page_num]
                text = page.get_text()
                
                # Clean up the text
                text = text.strip()
                
                if text:  # Only save non-empty pages
                    extracted_text[page_num + 1] = {
                        'page': page_num + 1,
                        'text': text,
                        'word_count': len(text.split())
                    }
                
                # Progress indicator
                if (page_num + 1) % 10 == 0:
                    print(f"✓ Processed {page_num + 1}/{end_page} pages")
            
            doc.close()
            self.extracted_data = extracted_text
            
            print(f"✅ Extraction complete! {len(extracted_text)} pages extracted")
            return extracted_text
            
        except Exception as e:
            print(f"❌ Error extracting PDF: {e}")
            return {}
    
    def extract_by_chapter(self, chapter_markers):
        """
        Extract text organized by chapters
        
        Args:
            chapter_markers: Dict like {'Chapter 1': (1, 15), 'Chapter 2': (16, 30)}
        
        Returns:
            Dictionary organized by chapters
        """
        doc = fitz.open(self.pdf_path)
        chapters = {}
        
        for chapter_name, (start_page, end_page) in chapter_markers.items():
            chapter_text = []
            
            for page_num in range(start_page - 1, end_page):  # Convert to 0-indexed
                if page_num < len(doc):
                    page = doc[page_num]
                    text = page.get_text()
                    chapter_text.append(text)
            
            chapters[chapter_name] = {
                'pages': f"{start_page}-{end_page}",
                'text': '\n\n'.join(chapter_text),
                'word_count': len(' '.join(chapter_text).split())
            }
            
            print(f"✓ Extracted {chapter_name}: {chapters[chapter_name]['word_count']} words")
        
        doc.close()
        return chapters
    
    def save_to_json(self, output_path, data=None):
        """Save extracted data to JSON file"""
        if data is None:
            data = self.extracted_data
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        print(f"💾 Saved to {output_path}")
    
    def save_to_txt(self, output_path, data=None):
        """Save extracted data to plain text file"""
        if data is None:
            data = self.extracted_data
        
        with open(output_path, 'w', encoding='utf-8') as f:
            for page_num, page_data in data.items():
                f.write(f"\n{'='*80}\n")
                f.write(f"PAGE {page_num}\n")
                f.write(f"{'='*80}\n\n")
                
                if isinstance(page_data, dict):
                    f.write(page_data.get('text', ''))
                else:
                    f.write(str(page_data))
                
                f.write("\n\n")
        
        print(f"💾 Saved to {output_path}")
    
    def search_text(self, query, case_sensitive=False):
        """Search for specific text in extracted content"""
        results = []
        
        for page_num, page_data in self.extracted_data.items():
            text = page_data.get('text', '')
            
            if not case_sensitive:
                text = text.lower()
                query = query.lower()
            
            if query in text:
                # Find context around the match
                index = text.find(query)
                start = max(0, index - 100)
                end = min(len(text), index + len(query) + 100)
                context = text[start:end]
                
                results.append({
                    'page': page_num,
                    'context': context,
                    'full_text': page_data.get('text', '')
                })
        
        return results


def extract_ncert_sample():
    """
    Sample extraction for NCERT PDF
    Modify this based on your actual PDF structure
    """
    
    # Path to your NCERT PDF
    pdf_path = "e:/ideatron_gyannova/NCERT_Class_6_8.pdf"
    
    if not os.path.exists(pdf_path):
        print(f"❌ PDF not found at {pdf_path}")
        print("Please update the pdf_path variable with the correct path")
        return
    
    extractor = NCERTExtractor(pdf_path)
    
    # Option 1: Extract first 50 pages for testing
    print("\n🚀 Starting extraction (first 50 pages for demo)...")
    extracted = extractor.extract_text_from_pdf(start_page=0, end_page=50)
    
    # Save to JSON
    extractor.save_to_json("ncert_extracted_sample.json")
    
    # Save to TXT for easy reading
    extractor.save_to_txt("ncert_extracted_sample.txt")
    
    # Option 2: Extract by chapters (example)
    # Uncomment and modify based on your PDF structure
    """
    chapter_markers = {
        'Class 6 - Chapter 1: Food': (1, 20),
        'Class 6 - Chapter 2: Components of Food': (21, 40),
        # Add more chapters...
    }
    
    chapters = extractor.extract_by_chapter(chapter_markers)
    extractor.save_to_json("ncert_by_chapters.json", chapters)
    """
    
    # Search example
    print("\n🔍 Searching for 'photosynthesis'...")
    results = extractor.search_text("photosynthesis")
    print(f"Found in {len(results)} pages")
    
    for result in results[:3]:  # Show first 3 results
        print(f"\nPage {result['page']}:")
        print(result['context'][:200] + "...")


if __name__ == "__main__":
    print("="*80)
    print("NCERT PDF Extractor for Gyaannova")
    print("="*80)
    
    extract_ncert_sample()
    
    print("\n✅ Extraction complete!")
    print("\n📝 Next steps:")
    print("1. Check 'ncert_extracted_sample.json' for structured data")
    print("2. Check 'ncert_extracted_sample.txt' for readable text")
    print("3. Use this data with gemma_tutor_backend.py")
