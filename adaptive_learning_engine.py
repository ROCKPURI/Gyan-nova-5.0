#!/usr/bin/env python3
"""
Adaptive Learning Engine for Multi-Subject Educational Platform
Implements intelligent tutoring system with real-time difficulty adjustment
"""

import json
import random
import math
import time
import os
import re
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, field
from enum import Enum
from ollama import Client


class DifficultyLevel(Enum):
    VERY_EASY = 1
    EASY = 2
    MEDIUM = 3
    HARD = 4


class Subject(Enum):
    MATHEMATICS = "mathematics"
    SCIENCE = "science"
    ENGLISH = "english"
    SOCIAL_STUDIES = "social_studies"
    HINDI = "hindi"


class LearningPath(Enum):
    REMEDIAL = "remedial"
    STANDARD = "standard"
    ACCELERATED = "accelerated"


@dataclass
class StudentPerformance:
    """Tracks student performance metrics"""
    total_attempts: int = 0
    correct_attempts: int = 0
    average_time: float = 0.0
    hint_usage_rate: float = 0.0
    confidence_level: float = 0.5
    streak_count: int = 0
    last_attempt_time: Optional[datetime] = None
    topic_mastery: Dict[str, float] = field(default_factory=dict)
    difficulty_performance: Dict[int, float] = field(default_factory=dict)


@dataclass
class Problem:
    """Represents a learning problem/question"""
    id: str
    subject: str
    topic: str
    difficulty: int
    question: str
    answer: str
    solution: str
    hint: str
    grade_level: int
    prerequisites: List[str] = field(default_factory=list)
    learning_objectives: List[str] = field(default_factory=list)


@dataclass
class StudentSession:
    """Tracks current learning session"""
    student_id: str
    subject: str
    current_topic: str
    current_difficulty: int
    problems_attempted: List[str] = field(default_factory=list)
    start_time: datetime = field(default_factory=datetime.now)
    performance_history: List[bool] = field(default_factory=list)


class AdaptiveLearningEngine:
    """
    Core adaptive learning engine that personalizes education based on student performance
    """
    
    def __init__(self, problems_database: Dict):
        self.problems_db = problems_database
        self.student_profiles: Dict[str, StudentPerformance] = {}
        self.active_sessions: Dict[str, StudentSession] = {}
        
        # Configuration parameters
        self.mastery_threshold = 0.75
        self.difficulty_adaptation_rate = 0.2
        self.hint_penalty = 0.1
        self.time_weight = 0.3
        self.accuracy_weight = 0.5
        self.consistency_weight = 0.2
        
    def create_student_profile(self, student_id: str) -> StudentPerformance:
        """Initialize new student profile with diagnostic assessment"""
        profile = StudentPerformance()
        self.student_profiles[student_id] = profile
        return profile
    
    def diagnose_weaknesses(self, student_id: str, subject: str) -> Dict[str, Any]:
        """
        Comprehensive diagnostic assessment to identify student weaknesses
        Returns detailed weakness analysis with recommendations
        """
        if student_id not in self.student_profiles:
            self.create_student_profile(student_id)
        
        profile = self.student_profiles[student_id]
        weaknesses = {}
        
        # Analyze performance patterns
        if profile.total_attempts > 0:
            overall_accuracy = profile.correct_attempts / profile.total_attempts
            
            # Check for low accuracy in specific difficulties
            for difficulty, performance in profile.difficulty_performance.items():
                if performance < self.mastery_threshold:
                    weaknesses[f"difficulty_{difficulty}"] = {
                        "type": "difficulty_struggle",
                        "level": difficulty,
                        "accuracy": performance,
                        "recommendation": self._get_difficulty_recommendation(difficulty, performance)
                    }
            
            # Check for slow problem-solving
            if profile.average_time > 120:  # 2 minutes threshold
                weaknesses["slow_problem_solving"] = {
                    "type": "speed_issue",
                    "average_time": profile.average_time,
                    "recommendation": "Practice basic concepts to improve speed"
                }
            
            # Check for high hint dependency
            if profile.hint_usage_rate > 0.5:
                weaknesses["hint_dependency"] = {
                    "type": "dependency_issue",
                    "hint_rate": profile.hint_usage_rate,
                    "recommendation": "Reduce hint usage to build independence"
                }
            
            # Analyze topic-specific weaknesses
            for topic, mastery in profile.topic_mastery.items():
                if mastery < self.mastery_threshold:
                    weaknesses[topic] = {
                        "type": "topic_weakness",
                        "mastery_level": mastery,
                        "recommendation": f"Focus on {topic} fundamentals"
                    }
        
        # If no clear weaknesses identified, provide general assessment
        if not weaknesses:
            weaknesses["general"] = {
                "type": "general_assessment",
                "recommendation": "Continue with balanced practice across all topics"
            }
        
        return weaknesses
    
    def _get_difficulty_recommendation(self, difficulty: int, performance: float) -> str:
        """Generate specific recommendations based on difficulty performance"""
        if difficulty == 1 and performance < 0.8:
            return "Review fundamental concepts and basic operations"
        elif difficulty == 2 and performance < 0.75:
            return "Practice more word problems and applications"
        elif difficulty == 3 and performance < 0.7:
            return "Work on multi-step problem solving strategies"
        elif difficulty == 4 and performance < 0.65:
            return "Break down complex problems into smaller steps"
        return "Continue practicing at current level"
    
    def recommend_learning_path(self, student_id: str, subject: str) -> LearningPath:
        """Recommend optimal learning path based on diagnostic results"""
        weaknesses = self.diagnose_weaknesses(student_id, subject)
        profile = self.student_profiles[student_id]
        
        # Decision logic for learning path selection
        if profile.total_attempts < 10:
            return LearningPath.STANDARD  # Default for new students
        
        # Count significant weaknesses
        significant_weaknesses = sum(1 for weakness in weaknesses.values() 
                                   if weakness.get("accuracy", 1) < 0.6 or 
                                   weakness.get("type") in ["speed_issue", "dependency_issue"])
        
        if significant_weaknesses >= 3:
            return LearningPath.REMEDIAL
        elif significant_weaknesses == 0 and profile.confidence_level > 0.8:
            return LearningPath.ACCELERATED
        else:
            return LearningPath.STANDARD
    
    def select_next_problem(self, student_id: str, subject: str, topic: Optional[str] = None) -> Problem:
        """
        Intelligently select the next problem based on student performance
        """
        profile = self.student_profiles.get(student_id)
        if not profile:
            profile = self.create_student_profile(student_id)
        
        # Determine optimal difficulty level
        target_difficulty = self._calculate_optimal_difficulty(profile)
        
        # Filter problems by criteria
        available_problems = self._get_available_problems(subject, topic, target_difficulty)
        
        if not available_problems:
            # Fallback to any available problem
            available_problems = self._get_all_problems(subject)
        
        # Select problem using intelligent algorithm
        selected_problem = self._intelligent_problem_selection(
            available_problems, profile, target_difficulty
        )
        
        return selected_problem
    
    def _calculate_optimal_difficulty(self, profile: StudentPerformance) -> int:
        """Calculate the optimal difficulty level for next problem"""
        if profile.total_attempts == 0:
            return 2  # Start with easy problems
        
        # Base calculation on recent performance
        recent_accuracy = self._calculate_recent_accuracy(profile)
        current_difficulty = profile.current_difficulty if hasattr(profile, 'current_difficulty') else 2
        
        # Adjust difficulty based on performance
        if recent_accuracy > 0.8:
            return min(4, current_difficulty + 1)  # Increase difficulty
        elif recent_accuracy < 0.6:
            return max(1, current_difficulty - 1)  # Decrease difficulty
        else:
            return current_difficulty  # Maintain current level
    
    def _calculate_recent_accuracy(self, profile: StudentPerformance, window: int = 5) -> float:
        """Calculate accuracy over recent attempts"""
        if profile.total_attempts == 0:
            return 0.5
        
        # For demo purposes, use overall accuracy
        return profile.correct_attempts / profile.total_attempts
    
    def _get_available_problems(self, subject: str, topic: Optional[str], difficulty: int) -> List[Problem]:
        """Get problems matching the criteria"""
        problems = []
        
        # Access problems from database
        subject_data = self.problems_db.get("subjects", {}).get(subject, {})
        
        # For now, return sample problems based on difficulty
        sample_problems = {
            "mathematics": [
                Problem("m1", "mathematics", "algebra", 2, "Solve: 2x + 5 = 13", "x = 4", 
                       "Subtract 5 from both sides: 2x = 8, then divide by 2: x = 4",
                       "Try to isolate x by performing the same operation on both sides", 7),
                Problem("m2", "mathematics", "geometry", 3, "Find the area of a rectangle with length 8cm and width 5cm", 
                       "40 cm²", "Area = length × width = 8 × 5 = 40 cm²",
                       "Remember the formula: Area = length × width", 7),
                Problem("m3", "mathematics", "fractions", 2, "Simplify: 12/16", "3/4", 
                       "Divide numerator and denominator by 4: 12÷4 / 16÷4 = 3/4",
                       "Find the greatest common divisor of 12 and 16", 6)
            ],
            "science": [
                Problem("s1", "science", "physics", 2, "What is the boiling point of water?", "100°C", 
                       "Water boils at 100°C at standard atmospheric pressure",
                       "Think about the temperature at which water changes to steam", 7),
                Problem("s2", "science", "chemistry", 3, "What is the chemical formula for water?", "H₂O", 
                       "Water consists of 2 hydrogen atoms and 1 oxygen atom",
                       "Remember that water has hydrogen and oxygen", 8)
            ],
            "social_studies": [
                Problem("sst1", "social_studies", "history", 2, "Who was the first Prime Minister of India?", "Jawaharlal Nehru",
                       "Jawaharlal Nehru was the first Prime Minister of independent India.",
                       "He was often called Chacha Nehru.", 6),
                Problem("sst2", "social_studies", "geography", 2, "Which is the largest continent in the world?", "Asia",
                       "Asia is the largest continent by both land area and population.",
                       "India is part of this continent.", 6),
                Problem("sst3", "social_studies", "civics", 3, "What is the minimum age for voting in India?", "18 years",
                       "The voting age in India is 18 years and above.",
                       "It was lowered from 21 to 18 in 1988.", 9),
                 Problem("sst4", "social_studies", "economics", 3, "Which sector is known as the service sector?", "Tertiary Sector",
                       "The Tertiary sector provides services rather than producing goods.",
                       "Banking, teaching, and transport belong to this sector.", 10)
            ]
        }
        
        return sample_problems.get(subject, [])
    
    def _get_all_problems(self, subject: str) -> List[Problem]:
        """Get all problems for a subject"""
        return self._get_available_problems(subject, None, 2)
    
    def _intelligent_problem_selection(self, problems: List[Problem], profile: StudentPerformance, 
                                     target_difficulty: int) -> Problem:
        """Intelligently select the best problem from available options"""
        if not problems:
            # Return a default problem
            return Problem("default", "mathematics", "general", 2, "What is 2 + 2?", "4", 
                          "2 + 2 = 4", "Count on your fingers", 1)
        
        # Score each problem based on various factors
        scored_problems = []
        for problem in problems:
            score = self._score_problem(problem, profile, target_difficulty)
            scored_problems.append((score, problem))
        
        # Select the highest scoring problem
        scored_problems.sort(key=lambda x: x[0], reverse=True)
        return scored_problems[0][1]
    
    def _score_problem(self, problem: Problem, profile: StudentPerformance, target_difficulty: int) -> float:
        """Score a problem based on its suitability for the student"""
        score = 0.0
        
        # Difficulty match (higher score for closer match to target)
        difficulty_match = 1.0 / (1.0 + abs(problem.difficulty - target_difficulty))
        score += difficulty_match * 0.4
        
        # Topic mastery (lower score for mastered topics)
        topic_mastery = profile.topic_mastery.get(problem.topic, 0.5)
        if topic_mastery < self.mastery_threshold:
            score += (1.0 - topic_mastery) * 0.3
        
        # Diversity (higher score for less recent topics)
        if problem.topic not in profile.recent_topics if hasattr(profile, 'recent_topics') else True:
            score += 0.2
        
        # Learning objectives alignment
        if hasattr(profile, 'learning_goals') and any(obj in problem.learning_objectives 
                                                      for obj in profile.learning_goals):
            score += 0.1
        
        return score
    
    def process_student_response(self, student_id: str, problem_id: str, is_correct: bool, 
                               response_time: float, used_hint: bool = False) -> Dict[str, Any]:
        """
        Process student response and update learning model
        """
        profile = self.student_profiles.get(student_id)
        if not profile:
            profile = self.create_student_profile(student_id)
        
        # Update performance metrics
        profile.total_attempts += 1
        if is_correct:
            profile.correct_attempts += 1
            profile.streak_count += 1
        else:
            profile.streak_count = 0
        
        # Update average response time
        if profile.average_time == 0:
            profile.average_time = response_time
        else:
            profile.average_time = (profile.average_time * 0.7) + (response_time * 0.3)
        
        # Update hint usage
        if used_hint:
            total_hints = profile.hint_usage_rate * (profile.total_attempts - 1) + 1
            profile.hint_usage_rate = total_hints / profile.total_attempts
        
        # Update confidence level
        accuracy = profile.correct_attempts / profile.total_attempts if profile.total_attempts > 0 else 0
        time_factor = min(1.0, 60 / response_time) if response_time > 0 else 1.0
        hint_factor = 1.0 - (profile.hint_usage_rate * self.hint_penalty)
        
        profile.confidence_level = (accuracy * self.accuracy_weight + 
                                  time_factor * self.time_weight + 
                                  hint_factor * self.consistency_weight)
        
        # Update topic mastery (simplified)
        # In real implementation, this would be more sophisticated
        problem = self._get_problem_by_id(problem_id)
        if problem and problem.topic in profile.topic_mastery:
            current_mastery = profile.topic_mastery[problem.topic]
            if is_correct:
                new_mastery = min(1.0, current_mastery + 0.1)
            else:
                new_mastery = max(0.0, current_mastery - 0.05)
            profile.topic_mastery[problem.topic] = new_mastery
        
        # Generate feedback and next steps
        feedback = self._generate_feedback(is_correct, response_time, used_hint, profile)
        
        return {
            "is_correct": is_correct,
            "feedback": feedback,
            "updated_metrics": {
                "accuracy": accuracy,
                "confidence": profile.confidence_level,
                "streak": profile.streak_count,
                "average_time": profile.average_time
            },
            "next_recommendation": self._get_next_recommendation(profile)
        }
    
    def _get_problem_by_id(self, problem_id: str) -> Optional[Problem]:
        """Retrieve problem by ID (simplified implementation)"""
        # In real implementation, this would query the database
        return None
    
    def _generate_feedback(self, is_correct: bool, response_time: float, 
                          used_hint: bool, profile: StudentPerformance) -> str:
        """Generate personalized feedback based on performance"""
        if is_correct:
            if response_time < 30:
                return "Excellent! Quick and accurate! 🎉"
            elif response_time < 60:
                return "Great job! Correct answer! 👍"
            else:
                return "Good work! Try to solve faster next time! 💪"
        else:
            if used_hint:
                return "Let's practice more! Review the hint and try again. 📚"
            else:
                return "Not quite right. Would you like a hint? 🤔"
    
    def _get_next_recommendation(self, profile: StudentPerformance) -> str:
        """Generate recommendation for next steps"""
        if profile.confidence_level > 0.8:
            return "You're doing great! Try some challenging problems."
        elif profile.confidence_level < 0.4:
            return "Let's build your confidence with some easier problems."
        else:
            return "Keep practicing at your current level."
    
    def get_learning_analytics(self, student_id: str) -> Dict[str, Any]:
        """Generate comprehensive learning analytics"""
        profile = self.student_profiles.get(student_id)
        if not profile:
            return {"error": "Student not found"}
        
        return {
            "overall_performance": {
                "total_attempts": profile.total_attempts,
                "accuracy": profile.correct_attempts / profile.total_attempts if profile.total_attempts > 0 else 0,
                "average_response_time": profile.average_time,
                "confidence_level": profile.confidence_level,
                "streak_count": profile.streak_count
            },
            "topic_mastery": profile.topic_mastery,
            "difficulty_performance": profile.difficulty_performance,
            "weaknesses": self.diagnose_weaknesses(student_id, ""),
            "recommendations": self._generate_learning_recommendations(profile)
        }
    
    def _generate_learning_recommendations(self, profile: StudentPerformance) -> List[str]:
        """Generate personalized learning recommendations"""
        recommendations = []
        
        if profile.hint_usage_rate > 0.6:
            recommendations.append("Try solving problems without hints to build independence")
        
        if profile.average_time > 120:
            recommendations.append("Practice basic concepts to improve speed")
        
        if profile.confidence_level < 0.5:
            recommendations.append("Focus on easier problems to build confidence")
        
        # Add more sophisticated recommendations based on topic analysis
        weak_topics = [topic for topic, mastery in profile.topic_mastery.items() 
                      if mastery < self.mastery_threshold]
        
        if weak_topics:
            recommendations.append(f"Focus on these topics: {', '.join(weak_topics[:3])}")
        
        return recommendations



class EduAIModel:
    """
    Education-focused AI Model using Qwen 0.5B (Tiny version) via Ollama.
    Provides intelligent tutoring, question generation, and doubt solving.
    """
    
    def __init__(self, model_name="qwen2.5:0.5b"):
        self.model_name = model_name
        self.ollama_api_base_url = "http://localhost:11434"
        self.llm = None
        self.engine = "READY"
        self._init_ollama_engine()
        
    def _init_ollama_engine(self) -> bool:
        """Initializes the Ollama client."""
        try:
            from ollama import Client
            self.llm = Client(host=self.ollama_api_base_url)
            self.llm.list() # Test connection
            print(f"Ollama initialized with model: {self.model_name}")
            return True
        except Exception as e:
            print(f"Failed to connect to Ollama: {e}")
            self.llm = None
            return False

    def calculate_accuracy(self, expected, generated, threshold=80):
        """Calculates accuracy using fuzzy matching (from accuracy/load.py)."""
        from fuzzywuzzy import fuzz
        similarity = fuzz.partial_ratio(expected.lower(), generated.lower())
        return similarity >= threshold, similarity

    def generate_text(self, prompt: str, max_length: int = 500) -> str:
        """Generates text using TinyLlama via Ollama."""
        if not self.llm:
            return ""
        try:
            response = self.llm.generate(
                model=self.model_name,
                prompt=prompt,
                options={'num_predict': max_length}
            )
            return response['response']
        except Exception as e:
            print(f"❌ TinyLlama Error: {e}")
            return ""

    def _get_ncert_context(self, topic):
        """Search for relevant context in the 6th grade text files."""
        search_terms = topic.lower().split()
        base_dirs = ["6th Science", "6th Social"]
        best_match_content = ""
        max_matches = 0
        
        for base_dir in base_dirs:
            if not os.path.exists(base_dir): continue
            for root, dirs, files in os.walk(base_dir):
                for file in files:
                    if file.endswith(".txt"):
                        try:
                            with open(os.path.join(root, file), 'r', encoding='utf-8', errors='ignore') as f:
                                content = f.read()
                                matches = sum(1 for term in search_terms if term in content.lower())
                                if matches > max_matches:
                                    max_matches = matches
                                    best_match_content = content[:2000]
                        except: pass
        return best_match_content

    def generate_ai_question(self, topic, problems_solved=0):
        """Generates a single MCQ based on topic and context."""
        context = self._get_ncert_context(topic)
        prompt = f"""
        You are an expert Class 6 teacher. Generate a Multiple Choice Question (MCQ) for the topic '{topic}'.
        {'Use this context: ' + context if context else ''}
        
        Format:
        Question: [Question Text]
        A. [Option]
        B. [Option]
        C. [Option]
        D. [Option]
        Answer: [Option Letter A/B/C/D]
        Explanation: [Short Explanation]
        """
        
        response = self.generate_text(prompt)
        parsed = self._parse_ai_response(response)
        if parsed:
            parsed['topic'] = topic
            parsed['difficulty'] = 1 if problems_solved < 5 else 2 if problems_solved < 15 else 3
            parsed['correct_answer'] = re.search(r"Answer:\s*([A-D])", response).group(1) if re.search(r"Answer:\s*([A-D])", response) else "A"
            return parsed
        return self._generate_mock_question(topic)

    def generate_ai_questions(self, topic, num_questions=5):
        """Generates multiple MCQs for a topic."""
        questions = []
        for i in range(num_questions):
            q = self.generate_ai_question(topic, problems_solved=i*5)
            # Ensure format compatibility with ai_question_auto_replacer.js
            formatted_q = {
                "question": q.get("question"),
                "options": [f"{chr(65+idx)}) {opt}" for idx, opt in enumerate(q.get("options", []))],
                "correct_answer": q.get("correct_answer", "A"),
                "explanation": q.get("explanation"),
                "difficulty": q.get("difficulty", "medium"),
                "topic": topic
            }
            questions.append(formatted_q)
        return questions


    def solve_doubt(self, doubt_text):
        """Answers student doubts using TinyLlama."""
        prompt = f"Student Question: {doubt_text}\nAnswer clearly as a teacher for Class 6-10 students."
        response = self.generate_text(prompt, max_length=200)
        if response:
            return f"<strong>Edu AI:</strong><br>{response}<br><br><em>💡 Check your textbook for more!</em>"
        return "I'm sorry, I couldn't process that doubt. Try rephrasing!"

    def _parse_ai_response(self, response: str) -> Optional[Dict]:
        """Parses MCQ response from LLM."""
        try:
            q_match = re.search(r"Question:\s*(.+?)\n", response, re.S)
            options = re.findall(r"([A-D])\.\s*(.+?)\n", response)
            a_match = re.search(r"Answer:\s*([A-D])", response)
            e_match = re.search(r"Explanation:\s*(.+)", response, re.S) or re.search(r"Explanation:\s*(.+)", response)
            
            if q_match and len(options) == 4 and a_match:
                correct_letter = a_match.group(1)
                ans_text = ""
                for letter, text in options:
                    if letter == correct_letter: ans_text = text.strip()
                
                return {
                    "question": q_match.group(1).strip(),
                    "options": [opt[1].strip() for opt in options],
                    "answer": ans_text,
                    "explanation": e_match.group(1).strip() if e_match else "No explanation provided."
                }
        except: pass
        return None

    def _generate_mock_question(self, topic):
        """Fallback mock question."""
        return {
            "question": f"Which of the following describes {topic}?",
            "options": ["Definition A", "Definition B", "Definition C", "Definition D"],
            "answer": "Definition A",
            "explanation": "This is a basic preview of the topic.",
            "difficulty": 1,
            "topic": topic
        }



# Example usage and testing
if __name__ == "__main__":
    # Initialize the engine with sample data
    sample_data = {
        "subjects": {
            "mathematics": {
                "topics": ["algebra", "geometry", "fractions"]
            }
        }
    }
    
    engine = AdaptiveLearningEngine(sample_data)
    
    # Test the system
    student_id = "student_001"
    
    print("=== Adaptive Learning Engine Demo ===")
    print(f"Creating profile for student: {student_id}")
    
    # Simulate some student responses
    responses = [
        {"correct": True, "time": 45, "hint": False},
        {"correct": True, "time": 38, "hint": False},
        {"correct": False, "time": 120, "hint": True},
        {"correct": True, "time": 52, "hint": False},
        {"correct": False, "time": 95, "hint": True}
    ]
    
    for i, response in enumerate(responses):
        result = engine.process_student_response(
            student_id, f"problem_{i}", 
            response["correct"], response["time"], response["hint"]
        )
        print(f"\nProblem {i+1}: {'Correct' if response['correct'] else 'Incorrect'}")
        print(f"Feedback: {result['feedback']}")
        print(f"Accuracy: {result['updated_metrics']['accuracy']:.2f}")
        print(f"Confidence: {result['updated_metrics']['confidence']:.2f}")
    
    # Generate analytics
    print("\n=== Learning Analytics ===")
    analytics = engine.get_learning_analytics(student_id)
    print(f"Overall Accuracy: {analytics['overall_performance']['accuracy']:.2f}")
    print(f"Average Response Time: {analytics['overall_performance']['average_response_time']:.1f}s")
    print(f"Confidence Level: {analytics['overall_performance']['confidence_level']:.2f}")
    
    print("\nRecommendations:")
    for rec in analytics['recommendations']:
        print(f"• {rec}")
    
    # Diagnose weaknesses
    print("\n=== Weakness Analysis ===")
    weaknesses = engine.diagnose_weaknesses(student_id, "mathematics")
    for weakness_type, details in weaknesses.items():
        print(f"{weakness_type}: {details['recommendation']}")
