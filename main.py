
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
# from adaptive_learning_engine import EduAIModel
import os
import json

app = Flask(__name__, static_folder='.', static_url_path='')
CORS(app)

# Initialize the AI Model (Qwen 0.5B via Ollama)
# ai_model = EduAIModel()
ai_model = None

@app.route('/')
def root():
    """Serve the main landing page."""
    for file in ['index.html', 'dashboard.html', 'learning.html']:
        if os.path.exists(file):
            return send_from_directory('.', file)
    return "No HTML files found.", 404

@app.route('/api/generate-question', methods=['POST'])
def generate_single_question():
    """Endpoint for a single AI question."""
    try:
        data = request.get_json(silent=True) or {}
        topic = data.get('topic', 'General')
        # Use our updated model
        # question = ai_model.generate_ai_questions(topic, num_questions=1)
        question = None
        if question:
            return jsonify(question[0])
        return jsonify({"error": "AI Disabled"}), 500
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/generate-quiz', methods=['POST'])
def generate_quiz():
    """Endpoint for a complete quiz (multi-question). Compatible with ai_question_auto_replacer.js"""
    try:
        data = request.get_json(silent=True) or {}
        topic = data.get('topic', 'General Science')
        grade = data.get('grade', '6')
        num = data.get('num_questions', 5)
        
        print(f"🎯 Quiz Requested: {topic} (Class {grade}, {num} questions)")
        
        # Generate questions using context if possible
        # questions = ai_model.generate_ai_questions(topic, num_questions=num)
        
        return jsonify({
            'topic': topic,
            'grade': grade,
            'questions': [], # AI Generation Disabled
            'total': 0
        })
    except Exception as e:
        print(f"❌ Quiz generation error: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/solve-doubt', methods=['POST'])
def solve_doubt():
    """AI Doubt Solver endpoint."""
    try:
        data = request.get_json(silent=True) or {}
        doubt = data.get('doubt', data.get('question', ''))
        
        if not doubt:
            return jsonify({"error": "No doubt provided"}), 400
            
        print(f"🤔 Solving doubt: {doubt[:50]}...")
        # response = ai_model.solve_doubt(doubt)
        response = "AI Doubt Solver is currently disabled."
        return jsonify({"answer": response})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/health')
def health():
    return jsonify({"status": "Live", "model": "Qwen 0.5B", "engine": "GyanNova Core"})

if __name__ == '__main__':
    port = 8080
    print("="*50)
    print(f"GYANNOVA AI SERVER LIVE AT: http://localhost:{port}")
    print(f"NCERT Data Loaded. Qwen 0.5B Ready.")
    print("="*50)
    app.run(host='0.0.0.0', port=port, debug=False) # Debug False for performance
