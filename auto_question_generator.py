"""
Automatic Question Generator for Gyaannova
Generates questions from JSON data and PDF content using Gemma AI
"""

import ollama
import json
import os
import fitz  # PyMuPDF
from pathlib import Path


class AutoQuestionGenerator:
    def __init__(self, model_name='gemma3:1b'):
        """
        Initialize the question generator
        
        Args:
            model_name: Ollama model to use
        """
        self.model_name = model_name
        self.generated_questions = []
        
        # Test connection
        try:
            ollama.list()
            print(f"✅ Connected to Ollama")
            print(f"🤖 Using model: {model_name}")
        except Exception as e:
            print(f"❌ Error: {e}")
            print("Make sure Ollama is running!")
    
    def extract_text_from_pdf(self, pdf_path, max_pages=100):
        """
        Extract text from PDF
        
        Args:
            pdf_path: Path to PDF file
            max_pages: Maximum pages to extract
            
        Returns:
            Dictionary with page-wise content
        """
        print(f"\n📄 Extracting from PDF: {pdf_path}")
        
        try:
            doc = fitz.open(pdf_path)
            total_pages = min(len(doc), max_pages)
            
            extracted_content = {}
            
            for page_num in range(total_pages):
                page = doc[page_num]
                text = page.get_text()
                
                if text.strip():
                    extracted_content[page_num + 1] = {
                        'page': page_num + 1,
                        'text': text.strip()
                    }
                
                if (page_num + 1) % 10 == 0:
                    print(f"  ✓ Processed {page_num + 1}/{total_pages} pages")
            
            doc.close()
            print(f"✅ Extracted {len(extracted_content)} pages")
            return extracted_content
            
        except Exception as e:
            print(f"❌ Error extracting PDF: {e}")
            return {}
    
    def load_json_content(self, json_path):
        """
        Load content from JSON file
        
        Args:
            json_path: Path to JSON file
            
        Returns:
            Loaded JSON data
        """
        print(f"\n📋 Loading JSON: {json_path}")
        
        try:
            with open(json_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            print(f"✅ Loaded JSON data")
            return data
            
        except Exception as e:
            print(f"❌ Error loading JSON: {e}")
            return None
    
    def generate_questions_from_text(self, content, topic, grade, num_questions=5, 
                                    difficulty='mixed', question_types='mixed'):
        """
        Generate questions from text content using AI
        
        Args:
            content: Text content to generate questions from
            topic: Topic name
            grade: Class/grade level
            num_questions: Number of questions to generate
            difficulty: 'easy', 'medium', 'hard', or 'mixed'
            question_types: 'mcq', 'short', 'long', or 'mixed'
            
        Returns:
            List of generated questions
        """
        print(f"\n🤖 Generating {num_questions} questions for: {topic} (Class {grade})")
        
        # Truncate content if too long (to avoid token limits)
        if len(content) > 3000:
            content = content[:3000] + "..."
        
        prompt = f"""You are an expert CBSE teacher creating questions for Class {grade} students.

Topic: {topic}
Content to base questions on:
{content}

Generate {num_questions} questions based on the above content.

Requirements:
- Questions should be CBSE-aligned and appropriate for Class {grade}
- Difficulty level: {difficulty}
- Question types: {question_types}
- Include a mix of conceptual understanding and application-based questions
- For MCQs, provide 4 options with the correct answer marked
- For other questions, provide the answer/solution

Format each question as:
Q[number]. [Question text]
Type: [MCQ/Short/Long]
Difficulty: [Easy/Medium/Hard]
Options (if MCQ):
A) [option]
B) [option]
C) [option]
D) [option]
Correct Answer: [A/B/C/D or the answer text]
Explanation: [Brief explanation]

Generate the questions now:"""
        
        try:
            response = ollama.chat(
                model=self.model_name,
                messages=[
                    {
                        'role': 'system',
                        'content': 'You are an expert CBSE teacher who creates high-quality educational questions.'
                    },
                    {
                        'role': 'user',
                        'content': prompt
                    }
                ]
            )
            
            questions_text = response['message']['content']
            
            # Parse and structure the questions
            questions = self._parse_generated_questions(questions_text, topic, grade)
            
            print(f"✅ Generated {len(questions)} questions")
            return questions
            
        except Exception as e:
            print(f"❌ Error generating questions: {e}")
            return []
    
    def _parse_generated_questions(self, text, topic, grade):
        """
        Parse AI-generated questions into structured format
        
        Args:
            text: Raw text from AI
            topic: Topic name
            grade: Grade level
            
        Returns:
            List of structured question dictionaries
        """
        questions = []
        
        # Split by question numbers
        parts = text.split('Q')
        
        for part in parts[1:]:  # Skip first empty part
            try:
                lines = part.strip().split('\n')
                
                # Extract question text (first line after number)
                question_text = lines[0].split('.', 1)[1].strip() if '.' in lines[0] else lines[0].strip()
                
                # Initialize question dict
                question = {
                    'question': question_text,
                    'topic': topic,
                    'grade': grade,
                    'type': 'Short',
                    'difficulty': 'Medium',
                    'options': [],
                    'correct_answer': '',
                    'explanation': ''
                }
                
                # Parse other fields
                for line in lines[1:]:
                    line = line.strip()
                    
                    if line.startswith('Type:'):
                        question['type'] = line.split(':', 1)[1].strip()
                    
                    elif line.startswith('Difficulty:'):
                        question['difficulty'] = line.split(':', 1)[1].strip()
                    
                    elif line.startswith(('A)', 'B)', 'C)', 'D)')):
                        question['options'].append(line)
                    
                    elif line.startswith('Correct Answer:'):
                        question['correct_answer'] = line.split(':', 1)[1].strip()
                    
                    elif line.startswith('Explanation:'):
                        question['explanation'] = line.split(':', 1)[1].strip()
                
                questions.append(question)
                
            except Exception as e:
                print(f"⚠️ Error parsing question: {e}")
                continue
        
        return questions
    
    def generate_from_pdf(self, pdf_path, grade_topics_map, questions_per_topic=5, max_pages=50):
        """
        Generate questions from PDF content
        
        Args:
            pdf_path: Path to PDF
            grade_topics_map: Dict like {6: ['Science - Food', 'Math - Numbers'], 7: [...]}
            questions_per_topic: Questions to generate per topic
            max_pages: Maximum PDF pages to process
            
        Returns:
            Dictionary of generated questions organized by grade and topic
        """
        print("\n" + "="*80)
        print("📚 GENERATING QUESTIONS FROM PDF")
        print("="*80)
        
        pdf_content = self.extract_text_from_pdf(pdf_path, max_pages)
        
        if not pdf_content:
            print("❌ No content extracted from PDF")
            return {}
        
        all_questions = {}
        full_text = "\n\n".join([page['text'] for page in pdf_content.values()])
        
        for grade, topics in grade_topics_map.items():
            all_questions[grade] = {}
            
            for topic in topics:
                print(f"\n📖 Processing: Class {grade} - {topic}")
                relevant_content = self._find_relevant_content(full_text, topic)
                
                if relevant_content:
                    questions = self.generate_questions_from_text(
                        relevant_content,
                        topic,
                        grade,
                        questions_per_topic
                    )
                    
                    all_questions[grade][topic] = questions
                    self.generated_questions.extend(questions)
                else:
                    print(f"⚠️ No relevant content found for {topic}")
        
        return all_questions
    
    def generate_from_text_file(self, text_path, grade_topics_map, questions_per_topic=5, max_length=50000):
        print("\n" + "="*80)
        print("📚 GENERATING QUESTIONS FROM TEXT FILE")
        print("="*80)
        
        if not os.path.exists(text_path):
            print(f"❌ Text file not found: {text_path}")
            return {}
        
        with open(text_path, "r", encoding="utf-8", errors="ignore") as f:
            full_text = f.read()
        
        if not full_text.strip():
            print("❌ No content in text file")
            return {}
        
        if len(full_text) > max_length:
            full_text = full_text[:max_length]
        
        all_questions = {}
        
        for grade, topics in grade_topics_map.items():
            all_questions[grade] = {}
            
            for topic in topics:
                print(f"\n📖 Processing: Class {grade} - {topic}")
                relevant_content = self._find_relevant_content(full_text, topic)
                
                if relevant_content:
                    questions = self.generate_questions_from_text(
                        relevant_content,
                        topic,
                        grade,
                        questions_per_topic
                    )
                    
                    all_questions[grade][topic] = questions
                    self.generated_questions.extend(questions)
                else:
                    print(f"⚠️ No relevant content found for {topic}")
        
        return all_questions
    
    def generate_from_json(self, json_path, questions_per_topic=5):
        """
        Generate questions from JSON content
        
        Args:
            json_path: Path to JSON file
            questions_per_topic: Questions to generate per topic
            
        Returns:
            Dictionary of generated questions
        """
        print("\n" + "="*80)
        print("📋 GENERATING QUESTIONS FROM JSON")
        print("="*80)
        
        json_data = self.load_json_content(json_path)
        
        if not json_data:
            print("❌ No data loaded from JSON")
            return {}
        
        all_questions = {}
        
        # Handle different JSON structures
        if isinstance(json_data, list):
            # List of questions/topics
            for item in json_data[:20]:  # Limit to first 20 items
                if isinstance(item, dict):
                    topic = item.get('topic', 'General')
                    grade = item.get('grade', item.get('class', 7))
                    content = item.get('content', item.get('text', str(item)))
                    
                    questions = self.generate_questions_from_text(
                        content,
                        topic,
                        grade,
                        questions_per_topic
                    )
                    
                    if grade not in all_questions:
                        all_questions[grade] = {}
                    
                    all_questions[grade][topic] = questions
                    self.generated_questions.extend(questions)
        
        elif isinstance(json_data, dict):
            # Dictionary structure
            for key, value in list(json_data.items())[:20]:  # Limit to first 20
                if isinstance(value, dict):
                    topic = value.get('topic', key)
                    grade = value.get('grade', value.get('class', 7))
                    content = value.get('content', value.get('text', str(value)))
                elif isinstance(value, str):
                    topic = key
                    grade = 7
                    content = value
                else:
                    continue
                
                questions = self.generate_questions_from_text(
                    content,
                    topic,
                    grade,
                    questions_per_topic
                )
                
                if grade not in all_questions:
                    all_questions[grade] = {}
                
                all_questions[grade][topic] = questions
                self.generated_questions.extend(questions)
        
        return all_questions
    
    def _find_relevant_content(self, full_text, topic, max_length=2000):
        """
        Find content relevant to a topic
        
        Args:
            full_text: Full text to search
            topic: Topic to find
            max_length: Maximum content length
            
        Returns:
            Relevant content string
        """
        # Simple keyword-based search
        topic_keywords = topic.lower().split()
        
        # Split into paragraphs
        paragraphs = full_text.split('\n\n')
        
        relevant_paragraphs = []
        
        for para in paragraphs:
            para_lower = para.lower()
            
            # Count keyword matches
            matches = sum(1 for keyword in topic_keywords if keyword in para_lower)
            
            if matches > 0:
                relevant_paragraphs.append((matches, para))
        
        # Sort by relevance
        relevant_paragraphs.sort(key=lambda x: x[0], reverse=True)
        
        # Combine top paragraphs
        content = '\n\n'.join([para for _, para in relevant_paragraphs[:5]])
        
        # Truncate if too long
        if len(content) > max_length:
            content = content[:max_length] + "..."
        
        return content if content else full_text[:max_length]
    
    def save_questions(self, output_path, questions_dict=None):
        """
        Save generated questions to JSON file
        
        Args:
            output_path: Path to save JSON
            questions_dict: Questions to save (uses self.generated_questions if None)
        """
        if questions_dict is None:
            questions_dict = {'all_questions': self.generated_questions}
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(questions_dict, f, indent=2, ensure_ascii=False)
        
        print(f"\n💾 Saved {len(self.generated_questions)} questions to {output_path}")


def main():
    """
    Main function to generate questions
    """
    print("="*80)
    print("🚀 Gyaannova - Automatic Question Generator")
    print("="*80)
    
    generator = AutoQuestionGenerator(model_name='gemma3:1b')
    
    grade_topics = {
        6: [
            'Science - Food and Nutrition',
            'Science - Plants',
            'Mathematics - Numbers',
            'Mathematics - Fractions'
        ],
        7: [
            'Science - Nutrition in Plants',
            'Science - Heat',
            'Mathematics - Integers',
            'Mathematics - Fractions and Decimals'
        ],
        8: [
            'Science - Crop Production',
            'Science - Microorganisms',
            'Mathematics - Rational Numbers',
            'Mathematics - Linear Equations'
        ],
        9: [
            'Science - Matter',
            'Science - Atoms and Molecules',
            'Mathematics - Number Systems',
            'Mathematics - Polynomials'
        ],
        10: [
            'Science - Chemical Reactions',
            'Science - Life Processes',
            'Mathematics - Real Numbers',
            'Mathematics - Quadratic Equations'
        ]
    }
    
    base_dir = os.path.dirname(os.path.abspath(__file__))
    pdf_path = os.path.join(base_dir, "NCERT_Class_6_8.pdf")
    text_path = os.path.join(base_dir, "6th Science", "6-8.txt")
    json_path = os.path.join(base_dir, "complete_class_9_10_questions.json")
    
    all_generated_questions = {}
    
    if os.path.exists(pdf_path):
        print(f"\n📄 Found PDF: {pdf_path}")
        pdf_questions = generator.generate_from_pdf(
            pdf_path,
            grade_topics,
            questions_per_topic=3,
            max_pages=50
        )
        all_generated_questions.update(pdf_questions)
    elif os.path.exists(text_path):
        print(f"\n📝 PDF not found, using text file instead: {text_path}")
        text_questions = generator.generate_from_text_file(
            text_path,
            grade_topics,
            questions_per_topic=3
        )
        all_generated_questions.update(text_questions)
    else:
        print(f"\n⚠️ Neither PDF nor text file found: {pdf_path}, {text_path}")
    
    if os.path.exists(json_path):
        print(f"\n📋 Found JSON: {json_path}")
        json_questions = generator.generate_from_json(
            json_path,
            questions_per_topic=2  # 2 questions per topic
        )
        
        # Merge with existing questions
        for grade, topics in json_questions.items():
            if grade not in all_generated_questions:
                all_generated_questions[grade] = {}
            all_generated_questions[grade].update(topics)
    else:
        print(f"\n⚠️ JSON not found: {json_path}")
    
    output_file = os.path.join(base_dir, "ai_generated_questions.json")
    generator.save_questions(output_file, all_generated_questions)
    
    # Print summary
    print("\n" + "="*80)
    print("📊 GENERATION SUMMARY")
    print("="*80)
    print(f"Total questions generated: {len(generator.generated_questions)}")
    print(f"\nQuestions by grade:")
    for grade in sorted(all_generated_questions.keys()):
        total = sum(len(questions) for questions in all_generated_questions[grade].values())
        print(f"  Class {grade}: {total} questions")
    
    print(f"\n✅ All questions saved to: {output_file}")
    print("\n🎉 Question generation complete!")


if __name__ == "__main__":
    main()
