"""
Real-time Question Generator for Gyaannova
Generates actual questions on-the-fly using Gemma AI
Integrates with your existing learning.html
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import ollama
import json
import random

app = Flask(__name__)
CORS(app)


class LiveQuestionGenerator:
    def __init__(self, model_name='tinyllama'):  # TinyLlama - FAST for low-end hardware!
        self.model_name = model_name
        self.question_cache = {}
        
        # Test connection
        try:
            ollama.list()
            print(f"✅ Connected to Ollama - {model_name}")
        except Exception as e:
            print(f"❌ Ollama not available: {e}")
    
    def generate_quiz_question(self, topic, grade, difficulty='medium', question_number=1):
        """
        Generate a single quiz question in real-time
        
        Args:
            topic: Topic like "Science - Nutrition in Animals"
            grade: Class level (6-10)
            difficulty: easy, medium, hard
            question_number: Question number in quiz
            
        Returns:
            Dictionary with question, options, answer, explanation
        """
        
        # Check cache first
        cache_key = f"{topic}_{grade}_{difficulty}_{question_number}"
        if cache_key in self.question_cache:
            return self.question_cache[cache_key]
        
        # ULTRA-SHORT prompt for MAXIMUM speed
        prompt = f"Class {grade} {topic} MCQ:\nQ:\nA)\nB)\nC)\nD)\nANS:\nWHY:"
        
        try:
            response = ollama.chat(
                model=self.model_name,
                messages=[{'role': 'user', 'content': prompt}],
                options={
                    'temperature': 0.5,      # Lower for faster generation
                    'num_predict': 100,      # VERY strict - max 100 tokens
                    'num_ctx': 256,          # Minimal context
                    'top_k': 10,             # Reduced for speed
                    'top_p': 0.8,
                    'repeat_penalty': 1.1,
                    'seed': 42               # Consistent results
                }
            )
            
            # Parse the response
            text = response['message']['content']
            question_data = self._parse_question(text, topic, grade, difficulty)
            
            # Cache it
            self.question_cache[cache_key] = question_data
            
            return question_data
            
        except Exception as e:
            print(f"Error generating question: {e}")
            # Return fallback question
            return self._get_fallback_question(topic, grade, difficulty)
    
    def _parse_question(self, text, topic, grade, difficulty):
        """Parse AI response into structured question"""
        
        lines = text.strip().split('\n')
        
        question = ""
        options = []
        correct = ""
        explanation = ""
        
        for line in lines:
            line = line.strip()
            
            if line.startswith('QUESTION:'):
                question = line.replace('QUESTION:', '').strip()
            elif line.startswith(('A)', 'B)', 'C)', 'D)')):
                options.append(line)
            elif line.startswith('CORRECT:'):
                correct = line.replace('CORRECT:', '').strip()
            elif line.startswith('EXPLANATION:'):
                explanation = line.replace('EXPLANATION:', '').strip()
        
        # Validate
        if not question or len(options) != 4 or not correct:
            raise ValueError("Invalid question format")
        
        return {
            'question': question,
            'options': options,
            'correct_answer': correct,
            'explanation': explanation,
            'topic': topic,
            'grade': grade,
            'difficulty': difficulty,
            'type': 'MCQ'
        }
    
    def _get_fallback_question(self, topic, grade, difficulty):
        """Fallback question if AI fails"""
        return {
            'question': f'Question about {topic} for Class {grade}',
            'options': [
                'A) Option A',
                'B) Option B',
                'C) Option C',
                'D) Option D'
            ],
            'correct_answer': 'A',
            'explanation': 'This is a fallback question. AI generation failed.',
            'topic': topic,
            'grade': grade,
            'difficulty': difficulty,
            'type': 'MCQ'
        }
    
    def generate_quiz(self, topic, grade, num_questions=5, difficulty='mixed'):
        """
        Generate a complete quiz
        
        Args:
            topic: Topic name
            grade: Class level
            num_questions: Number of questions
            difficulty: 'easy', 'medium', 'hard', or 'mixed'
            
        Returns:
            List of questions
        """
        questions = []
        
        for i in range(num_questions):
            # Vary difficulty if mixed
            if difficulty == 'mixed':
                if i < num_questions // 3:
                    q_difficulty = 'easy'
                elif i < 2 * num_questions // 3:
                    q_difficulty = 'medium'
                else:
                    q_difficulty = 'hard'
            else:
                q_difficulty = difficulty
            
            question = self.generate_quiz_question(topic, grade, q_difficulty, i + 1)
            questions.append(question)
            
            print(f"✓ Generated question {i + 1}/{num_questions}")
        
        return questions


# region Initialization
# Initialize generator with TinyLlama (FAST for i5 7th gen!)
generator = LiveQuestionGenerator(model_name='tinyllama')
# endregion


# region API Endpoints

@app.route('/api/generate-question', methods=['POST'])
def generate_question():
    """
    Generate a single question
    
    Request:
    {
        "topic": "Science - Nutrition in Animals",
        "grade": 7,
        "difficulty": "medium",
        "question_number": 1
    }
    """
    data = request.json
    
    topic = data.get('topic', 'General Science')
    grade = data.get('grade', 7)
    difficulty = data.get('difficulty', 'medium')
    question_number = data.get('question_number', 1)
    
    question = generator.generate_quiz_question(topic, grade, difficulty, question_number)
    
    return jsonify(question)


@app.route('/api/generate-quiz', methods=['POST'])
def generate_quiz():
    """
    Generate a complete quiz
    
    Request:
    {
        "topic": "Science - Nutrition in Animals",
        "grade": 7,
        "num_questions": 5,
        "difficulty": "mixed"
    }
    """
    data = request.json
    
    topic = data.get('topic', 'General Science')
    grade = data.get('grade', 7)
    num_questions = data.get('num_questions', 5)
    difficulty = data.get('difficulty', 'mixed')
    
    questions = generator.generate_quiz(topic, grade, num_questions, difficulty)
    
    return jsonify({
        'topic': topic,
        'grade': grade,
        'questions': questions,
        'total': len(questions)
    })


@app.route('/api/health', methods=['GET'])
def health():
    """Health check"""
    return jsonify({
        'status': 'running',
        'service': 'Live Question Generator',
        'model': generator.model_name
    })


if __name__ == '__main__':
    print("="*80)
    print("🎯 Gyaannova - Live Question Generator")
    print("="*80)
    print(f"🤖 Model: {generator.model_name}")
    print(f"🌐 API: http://localhost:5001")
    print("\n📝 Endpoints:")
    print("  POST /api/generate-question - Generate single question")
    print("  POST /api/generate-quiz - Generate complete quiz")
    print("  GET  /api/health - Health check")
    print("\n✅ Starting server...")
    print("="*80)
    print()
    
    app.run(debug=True, port=5001)
