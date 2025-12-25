"""
Gemma AI Tutor Backend for Gyaannova
Uses Ollama + Gemma 2 2B for personalized tutoring
"""

import ollama
import json
import os
from flask import Flask, request, jsonify
from flask_cors import CORS


app = Flask(__name__)
CORS(app)  # Enable CORS for frontend communication


class GemmatuTor:
    def __init__(self, model_name='phi3.5'):  # Phi-3.5 Mini - trained on textbook data!
        """
        Initialize Gemma Tutor
        
        Args:
            model_name: Ollama model to use (default: gemma2:2b)
        """
        self.model_name = model_name
        self.knowledge_base = {}
        self.conversation_history = []
        
        # Test connection to Ollama
        try:
            ollama.list()
            print(f"✅ Connected to Ollama")
            print(f"🤖 Using model: {model_name}")
        except Exception as e:
            print(f"❌ Error connecting to Ollama: {e}")
            print("Make sure Ollama is running!")
    
    def load_knowledge_base(self, json_path=None, text_path=None):
        """
        Load NCERT content from JSON or text files
        
        Args:
            json_path: Path to JSON file with extracted content
            text_path: Path to text file with extracted content
        """
        if json_path and os.path.exists(json_path):
            with open(json_path, 'r', encoding='utf-8') as f:
                self.knowledge_base = json.load(f)
            print(f"📚 Loaded knowledge base from {json_path}")
            print(f"📄 Total entries: {len(self.knowledge_base)}")
        
        elif text_path and os.path.exists(text_path):
            with open(text_path, 'r', encoding='utf-8') as f:
                content = f.read()
            self.knowledge_base = {'full_text': content}
            print(f"📚 Loaded knowledge base from {text_path}")
        
        else:
            print("⚠️ No knowledge base loaded. Using general knowledge only.")
    
    def search_context(self, query, max_results=3):
        """
        Search for relevant context in knowledge base
        
        Args:
            query: User's question
            max_results: Maximum number of relevant sections to return
        
        Returns:
            String with relevant context
        """
        if not self.knowledge_base:
            return ""
        
        # Simple keyword-based search
        query_lower = query.lower()
        keywords = query_lower.split()
        
        relevant_sections = []
        
        for page_num, page_data in self.knowledge_base.items():
            if isinstance(page_data, dict):
                text = page_data.get('text', '').lower()
            else:
                text = str(page_data).lower()
            
            # Count keyword matches
            matches = sum(1 for keyword in keywords if keyword in text)
            
            if matches > 0:
                relevant_sections.append({
                    'page': page_num,
                    'text': page_data.get('text', '') if isinstance(page_data, dict) else str(page_data),
                    'relevance': matches
                })
        
        # Sort by relevance
        relevant_sections.sort(key=lambda x: x['relevance'], reverse=True)
        
        # Get top results
        context_parts = []
        for section in relevant_sections[:max_results]:
            # Limit text length
            text = section['text'][:500]
            context_parts.append(f"[From Page {section['page']}]\n{text}")
        
        return "\n\n".join(context_parts)
    
    def get_tutor_response(self, student_question, grade_level=None, topic=None, 
                          learning_style='simple', provide_hint=False):
        """
        Get AI tutor response
        
        Args:
            student_question: The student's question
            grade_level: Class level (6-10)
            topic: Subject topic
            learning_style: 'simple', 'detailed', or 'visual'
            provide_hint: If True, give hints instead of full answers for problems
        
        Returns:
            AI tutor's response
        """
        
        # Search for relevant context
        context = self.search_context(student_question)
        
        # Build the prompt
        system_prompt = f"""You are Gyaannova AI Tutor, designed for Indian CBSE students (Classes 6-10).

Your teaching style:
- Explain concepts in simple, clear language
- Use real-world examples relevant to Indian students
- For math problems, show step-by-step solutions
- For science, use everyday analogies
- Be encouraging and supportive
- Use Hindi words where appropriate (like "samajh aaya?" = understood?)

Teaching mode: {learning_style}
"""
        
        if grade_level:
            system_prompt += f"\nStudent's class: {grade_level}"
        
        if topic:
            system_prompt += f"\nCurrent topic: {topic}"
        
        if provide_hint:
            system_prompt += "\n\nIMPORTANT: For this problem, provide a HINT only, not the full solution. Guide the student to think."
        
        user_prompt = f"""Student Question: {student_question}"""
        
        if context:
            user_prompt += f"\n\nRelevant NCERT Content:\n{context}"
        
        user_prompt += "\n\nProvide a clear, helpful explanation:"
        
        try:
            # Call Ollama
            response = ollama.chat(
                model=self.model_name,
                messages=[
                    {'role': 'system', 'content': system_prompt},
                    {'role': 'user', 'content': user_prompt}
                ]
            )
            
            answer = response['message']['content']
            
            # Store in conversation history
            self.conversation_history.append({
                'question': student_question,
                'answer': answer,
                'context_used': bool(context)
            })
            
            return answer
            
        except Exception as e:
            error_msg = f"Error getting response from Gemma: {e}"
            print(f"❌ {error_msg}")
            return f"Sorry, I encountered an error. Please make sure Ollama is running with the command: ollama run {self.model_name}"
    
    def generate_practice_questions(self, topic, grade_level, num_questions=5):
        """
        Generate practice questions on a topic
        
        Args:
            topic: Subject topic
            grade_level: Class level
            num_questions: Number of questions to generate
        
        Returns:
            List of practice questions
        """
        prompt = f"""Generate {num_questions} practice questions for Class {grade_level} students on the topic: {topic}

Requirements:
- Questions should be CBSE-aligned
- Mix of difficulty levels (easy, medium, hard)
- Include both conceptual and application-based questions
- Format: Return as a numbered list

Generate the questions:"""
        
        try:
            response = ollama.chat(
                model=self.model_name,
                messages=[
                    {'role': 'user', 'content': prompt}
                ]
            )
            
            return response['message']['content']
            
        except Exception as e:
            return f"Error generating questions: {e}"


# Initialize the tutor with Phi-3.5 Mini (FAST + Educational!)
tutor = GemmatuTor(model_name='phi3.5')

# Load knowledge base (if available)
if os.path.exists('ncert_extracted_sample.json'):
    tutor.load_knowledge_base(json_path='ncert_extracted_sample.json')
elif os.path.exists('ncert_extracted_sample.txt'):
    tutor.load_knowledge_base(text_path='ncert_extracted_sample.txt')


# Flask API Endpoints

@app.route('/api/ask', methods=['POST'])
def ask_question():
    """
    API endpoint for asking questions
    
    Request body:
    {
        "question": "What is photosynthesis?",
        "grade": 7,
        "topic": "Science - Nutrition in Plants",
        "learning_style": "simple",
        "hint_only": false
    }
    """
    data = request.json
    
    question = data.get('question', '')
    grade = data.get('grade')
    topic = data.get('topic')
    learning_style = data.get('learning_style', 'simple')
    hint_only = data.get('hint_only', False)
    
    if not question:
        return jsonify({'error': 'No question provided'}), 400
    
    answer = tutor.get_tutor_response(
        student_question=question,
        grade_level=grade,
        topic=topic,
        learning_style=learning_style,
        provide_hint=hint_only
    )
    
    return jsonify({
        'question': question,
        'answer': answer,
        'grade': grade,
        'topic': topic
    })


@app.route('/api/generate-questions', methods=['POST'])
def generate_questions():
    """
    API endpoint for generating practice questions
    
    Request body:
    {
        "topic": "Photosynthesis",
        "grade": 7,
        "count": 5
    }
    """
    data = request.json
    
    topic = data.get('topic', '')
    grade = data.get('grade', 7)
    count = data.get('count', 5)
    
    if not topic:
        return jsonify({'error': 'No topic provided'}), 400
    
    questions = tutor.generate_practice_questions(topic, grade, count)
    
    return jsonify({
        'topic': topic,
        'grade': grade,
        'questions': questions
    })


@app.route('/api/health', methods=['GET'])
def health_check():
    """Check if the API is running"""
    return jsonify({
        'status': 'running',
        'model': tutor.model_name,
        'knowledge_base_loaded': bool(tutor.knowledge_base)
    })


if __name__ == '__main__':
    print("="*80)
    print("🚀 Gyaannova AI Tutor Backend")
    print("="*80)
    print(f"🤖 Model: {tutor.model_name}")
    print(f"📚 Knowledge Base: {'Loaded' if tutor.knowledge_base else 'Not loaded'}")
    print(f"🌐 API will run on: http://localhost:5000")
    print("="*80)
    print("\n📝 API Endpoints:")
    print("  POST /api/ask - Ask a question")
    print("  POST /api/generate-questions - Generate practice questions")
    print("  GET  /api/health - Health check")
    print("\n✅ Starting server...\n")
    
    app.run(debug=True, port=5000)
