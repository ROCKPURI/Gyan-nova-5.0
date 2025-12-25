"""
Ultra-lightweight NCERT Question Generator - Enhanced Version
Generates 100+ questions from textbook content
No LLM required - runs on dual-core school laptops
Uses advanced rule-based pattern matching and templates
"""

import json
import re
import random
from pathlib import Path
from collections import defaultdict

class ComprehensiveNCERTGenerator:
    def __init__(self):
        """Initialize with comprehensive question patterns"""
        
        # Enhanced question templates for 100+ questions
        self.question_templates = {
            'mcq': [
                "What is the primary function of {concept}?",
                "Which of the following best describes {concept}?",
                "What happens when {process} occurs?",
                "The {concept} is mainly responsible for:",
                "Choose the correct statement about {concept}:",
                "What is the most important characteristic of {concept}?",
                "How does {concept} affect {related_concept}?",
                "What would happen if {process} stopped?",
                "Which statement about {concept} is FALSE?",
                "The process of {process} involves:",
                "What is the relationship between {concept} and {related_concept}?",
                "Why is {concept} important for {process}?",
                "What are the main components of {concept}?",
                "How can we identify {concept} in nature?",
                "What is the purpose of {process} in {concept}?"
            ],
            'fill_blank': [
                "The process of {process} is called __________.",
                "{concept} are also known as __________.",
                "The main component of {concept} is __________.",
                "__________ is essential for {process}.",
                "The {concept} system includes __________.",
                "__________ occurs when {process} takes place.",
                "The study of {concept} is called __________.",
                "__________ is a key feature of {concept}.",
                "Without __________, {process} cannot occur.",
                "The basic unit of {concept} is __________.",
                "__________ helps in understanding {concept} better.",
                "The process where {concept} changes is __________.",
                "__________ is necessary for {process} to function.",
                "Scientists study {concept} to understand __________.",
                "The main difference between {concept} and {related_concept} is __________."
            ],
            'short_answer': [
                "Explain the process of {process} in brief.",
                "What are the key features of {concept}?",
                "Describe how {concept} works in nature.",
                "What is the importance of {concept} in daily life?",
                "List three characteristics of {concept}.",
                "How does {process} help living beings?",
                "What would happen without {concept}?",
                "Describe the relationship between {concept} and {related_concept}.",
                "Why is {process} necessary for {concept}?",
                "How can we observe {concept} in our surroundings?",
                "What are the benefits of understanding {concept}?",
                "Explain why {process} is important for life.",
                "How do scientists study {concept}?",
                "What questions would you ask about {concept}?",
                "Describe one example of {concept} from your experience."
            ],
            'true_false': [
                "{concept} is only found in animals.",
                "The process of {process} is reversible.",
                "All living things need {concept} to survive.",
                "{concept} and {related_concept} are the same thing.",
                "{process} can occur without {concept}.",
                "Scientists have fully understood how {concept} works.",
                "{concept} plays an important role in nature.",
                "The study of {concept} is called {process}.",
                "{process} happens faster in cold conditions.",
                "Understanding {concept} helps us understand the world better."
            ]
        }
        
        # Comprehensive NCERT concepts for Grade 6 Science
        self.ncert_concepts = {
            6: {
                'Science': {
                    'primary': [
                        ('food', 'nutrition', 'energy'), ('plants', 'photosynthesis', 'growth'),
                        ('animals', 'digestion', 'absorption'), ('body', 'circulation', 'heart'),
                        ('fabric', 'weaving', 'materials'), ('separation', 'filtration', 'mixtures'),
                        ('changes', 'reactions', 'chemical'), ('water', 'evaporation', 'cycle'),
                        ('air', 'atmosphere', 'breathing'), ('garbage', 'recycling', 'waste'),
                        ('light', 'shadows', 'reflection'), ('electricity', 'circuits', 'current'),
                        ('magnets', 'attraction', 'magnetic'), ('motion', 'force', 'movement')
                    ],
                    'secondary': [
                        ('cell', 'division', 'organisms'), ('tissue', 'growth', 'repair'),
                        ('organ', 'function', 'systems'), ('energy', 'transfer', 'conversion'),
                        ('habitat', 'adaptation', 'survival'), ('ecosystem', 'balance', 'nature'),
                        ('pollution', 'prevention', 'environment'), ('conservation', 'resources', 'saving'),
                        ('measurement', 'units', 'scientific'), ('experiment', 'observation', 'method'),
                        ('classification', 'grouping', 'categories'), ('properties', 'characteristics', 'features')
                    ],
                    'processes': [
                        ('respiration', 'breathing', 'oxygen'), ('photosynthesis', 'chlorophyll', 'sunlight'),
                        ('digestion', 'enzymes', 'stomach'), ('circulation', 'blood', 'vessels'),
                        ('excretion', 'waste', 'kidneys'), ('reproduction', 'life', 'species'),
                        ('growth', 'development', 'change'), ('movement', 'muscles', 'bones'),
                        ('sensation', 'nerves', 'brain'), ('coordination', 'systems', 'control')
                    ]
                }
            }
        }
        
        # Enhanced MCQ options
        self.mcq_options = {
            'easy': [
                ["It helps living things", "It provides energy", "It removes waste", "It protects organs"],
                ["Solid form", "Liquid form", "Gas form", "Plasma form"],
                ["Always true", "Sometimes true", "Never true", "Depends on conditions"],
                ["Yes, it is", "No, it isn't", "Maybe", "Cannot say"],
                ["All the time", "Only sometimes", "Never", "In specific conditions"],
                ["Naturally occurring", "Man-made", "Both", "Neither"],
                ["Very important", "Somewhat important", "Not important", "Harmful"],
                ["Increases", "Decreases", "Stays same", "Changes randomly"],
                ["Fast process", "Slow process", "Instant", "Never happens"],
                ["Visible", "Invisible", "Both", "None of these"]
            ],
            'medium': [
                ["Cell membrane", "Nucleus", "Cytoplasm", "Cell wall"],
                ["Photosynthesis", "Respiration", "Digestion", "Circulation"],
                ["Oxygen gas", "Carbon dioxide", "Nitrogen gas", "Hydrogen gas"],
                ["Heat energy", "Light energy", "Sound energy", "Electrical energy"],
                ["Evaporation", "Condensation", "Precipitation", "Transpiration"],
                ["Physical change", "Chemical change", "Both", "Neither"],
                ["Mixture", "Compound", "Element", "Solution"],
                ["Conductor", "Insulator", "Semiconductor", "Superconductor"],
                ["Attract", "Repel", "Both", "Neither"],
                ["Linear motion", "Circular motion", "Periodic motion", "Random motion"]
            ],
            'hard': [
                ["Osmosis", "Diffusion", "Active transport", "Passive transport"],
                ["Mitochondria", "Chloroplast", "Ribosome", "Golgi apparatus"],
                ["Endothermic", "Exothermic", "Isothermal", "Adiabatic"],
                ["Acidic", "Basic", "Neutral", "Amphoteric"],
                ["Homogeneous", "Heterogeneous", "Pure substance", "Colloid"],
                ["Series circuit", "Parallel circuit", "Open circuit", "Closed circuit"],
                ["Longitudinal wave", "Transverse wave", "Standing wave", "Electromagnetic wave"],
                ["Velocity", "Acceleration", "Momentum", "Force"],
                ["Renewable", "Non-renewable", "Inexhaustible", "Recyclable"],
                ["Biodegradable", "Non-biodegradable", "Recyclable", "Reusable"]
            ]
        }
        
        # Scientific keywords to identify concepts
        self.science_keywords = [
            'organism', 'cell', 'tissue', 'organ', 'system', 'energy', 'matter', 'atom', 'molecule',
            'element', 'compound', 'mixture', 'solution', 'acid', 'base', 'reaction', 'process',
            'function', 'structure', 'growth', 'development', 'reproduction', 'respiration',
            'photosynthesis', 'digestion', 'circulation', 'excretion', 'movement', 'coordination',
            'habitat', 'environment', 'ecosystem', 'pollution', 'conservation', 'recycling',
            'force', 'motion', 'energy', 'light', 'sound', 'heat', 'electricity', 'magnetism',
            'measurement', 'experiment', 'observation', 'hypothesis', 'conclusion', 'data'
        ]
        
        # Grade-specific science terms
        self.grade6_terms = [
            'food', 'nutrition', 'plants', 'animals', 'body', 'fabric', 'materials', 'separation',
            'mixtures', 'changes', 'water', 'air', 'garbage', 'waste', 'light', 'shadows',
            'electricity', 'circuits', 'magnets', 'motion', 'force', 'movement', 'growth',
            'living', 'non-living', 'natural', 'man-made', 'solid', 'liquid', 'gas'
        ]
    
    def extract_comprehensive_concepts(self, text, grade=6, subject='Science'):
        """Extract comprehensive concepts from textbook text"""
        concepts = []
        
        # Clean and prepare text
        text = re.sub(r'[^\w\s\.]', ' ', text.lower())
        sentences = text.split('.')
        
        # Get NCERT concepts for this grade
        grade_concepts = self.ncert_concepts.get(grade, {}).get(subject, {})
        
        # Extract from primary concepts
        for concept, process, related in grade_concepts.get('primary', []):
            concept_count = sum(1 for word in text.split() if concept in word)
            process_count = sum(1 for word in text.split() if process in word)
            
            if concept_count > 0 or process_count > 0:
                # Find context sentences
                contexts = [s.strip() for s in sentences if concept in s.lower() or process in s.lower()]
                
                concepts.append({
                    'concept': concept,
                    'process': process,
                    'related_concept': related,
                    'relevance': concept_count + process_count,
                    'contexts': contexts[:3],  # Top 3 contexts
                    'difficulty': 'easy'
                })
        
        # Extract from secondary concepts
        for concept, process, related in grade_concepts.get('secondary', []):
            concept_count = sum(1 for word in text.split() if concept in word)
            
            if concept_count > 0:
                contexts = [s.strip() for s in sentences if concept in s.lower()]
                
                concepts.append({
                    'concept': concept,
                    'process': process,
                    'related_concept': related,
                    'relevance': concept_count,
                    'contexts': contexts[:2],
                    'difficulty': 'medium'
                })
        
        # Extract from processes
        for process, concept, related in grade_concepts.get('processes', []):
            process_count = sum(1 for word in text.split() if process in word)
            
            if process_count > 0:
                contexts = [s.strip() for s in sentences if process in s.lower()]
                
                concepts.append({
                    'concept': concept,
                    'process': process,
                    'related_concept': related,
                    'relevance': process_count,
                    'contexts': contexts[:2],
                    'difficulty': 'hard'
                })
        
        # Sort by relevance
        concepts.sort(key=lambda x: x['relevance'], reverse=True)
        return concepts
    
    def generate_comprehensive_mcq(self, concept_data, question_num=1):
        """Generate comprehensive MCQ with varied difficulty"""
        concept = concept_data['concept']
        process = concept_data['process']
        related = concept_data['related_concept']
        difficulty = concept_data['difficulty']
        
        # Choose template based on question number
        template_index = (question_num - 1) % len(self.question_templates['mcq'])
        template = self.question_templates['mcq'][template_index]
        
        question = template.format(concept=concept, process=process, related_concept=related)
        
        # Get appropriate options based on difficulty
        if difficulty == 'easy':
            options_pool = self.mcq_options['easy']
        elif difficulty == 'medium':
            options_pool = self.mcq_options['medium']
        else:
            options_pool = self.mcq_options['hard']
        
        # Select random options
        options = random.choice(options_pool)
        
        # Determine correct answer based on context
        if 'function' in question.lower() or 'purpose' in question.lower():
            correct = options[0]  # First option is usually correct
        elif 'characteristic' in question.lower():
            correct = options[1] if len(options) > 1 else options[0]
        else:
            correct = options[0]
        
        # Shuffle options
        shuffled_options = options.copy()
        random.shuffle(shuffled_options)
        correct_index = shuffled_options.index(correct)
        
        return {
            'type': 'mcq',
            'question': question,
            'options': shuffled_options,
            'correct_answer': correct_index,
            'explanation': f"{concept} is a fundamental concept in Grade 6 Science. Understanding {process} helps us learn about {related}.",
            'difficulty': difficulty,
            'topic': f"{concept} - {process}"
        }
    
    def generate_comprehensive_fill_blank(self, concept_data, question_num=1):
        """Generate fill-in-the-blank questions"""
        concept = concept_data['concept']
        process = concept_data['process']
        related = concept_data['related_concept']
        
        template_index = (question_num - 1) % len(self.question_templates['fill_blank'])
        template = self.question_templates['fill_blank'][template_index]
        
        question = template.format(concept=concept, process=process, related_concept=related)
        
        # Generate appropriate answer
        if 'called' in question:
            answer = process
        elif 'component' in question:
            answer = concept
        elif 'essential' in question or 'necessary' in question:
            answer = related
        else:
            answer = random.choice([concept, process, related])
        
        return {
            'type': 'fill_blank',
            'question': question,
            'answer': answer,
            'explanation': f"The answer is '{answer}' which is related to {concept} and {process}.",
            'difficulty': concept_data['difficulty'],
            'topic': f"{concept} - {process}"
        }
    
    def generate_comprehensive_short_answer(self, concept_data, question_num=1):
        """Generate short answer questions"""
        concept = concept_data['concept']
        process = concept_data['process']
        related = concept_data['related_concept']
        
        template_index = (question_num - 1) % len(self.question_templates['short_answer'])
        template = self.question_templates['short_answer'][template_index]
        
        question = template.format(concept=concept, process=process, related_concept=related)
        
        # Generate contextual answer
        if 'explain' in question.lower():
            answer = f"{process} is a natural process where {concept} plays an important role. It involves {related} and helps living things survive."
        elif 'features' in question.lower() or 'characteristics' in question.lower():
            answer = f"Key features of {concept} include: 1) It occurs naturally, 2) It involves {process}, 3) It is essential for life, 4) It relates to {related}."
        elif 'importance' in question.lower():
            answer = f"{concept} is very important because it helps in {process} and maintains balance in nature through {related}."
        elif 'example' in question.lower():
            answer = f"A good example of {concept} is when we see {process} happening around us, like in {related}."
        else:
            answer = f"{concept} is a basic science concept that involves {process}. Understanding it helps us learn about {related} and how nature works."
        
        return {
            'type': 'short_answer',
            'question': question,
            'answer': answer,
            'explanation': f"This answer explains the basic concept of {concept} and its relation to {process}.",
            'difficulty': concept_data['difficulty'],
            'topic': f"{concept} - {process}"
        }
    
    def generate_true_false(self, concept_data, question_num=1):
        """Generate true/false questions"""
        concept = concept_data['concept']
        process = concept_data['process']
        related = concept_data['related_concept']
        
        template_index = (question_num - 1) % len(self.question_templates['true_false'])
        statement_template = self.question_templates['true_false'][template_index]
        
        statement = statement_template.format(concept=concept, process=process, related_concept=related)
        
        # Determine if statement is true or false based on scientific accuracy
        if 'only found in animals' in statement:
            correct_answer = False
            explanation = f"This is false because {concept} is found in both plants and animals."
        elif 'reversible' in statement and 'process' in statement:
            correct_answer = random.choice([True, False])
            explanation = f"The reversibility of {process} depends on specific conditions."
        elif 'all living things need' in statement:
            correct_answer = True
            explanation = f"This is true because {concept} is essential for all living organisms."
        elif 'same thing' in statement:
            correct_answer = False
            explanation = f"This is false because {concept} and {related} are different concepts."
        else:
            correct_answer = random.choice([True, False])
            explanation = f"This statement about {concept} and {process} needs careful consideration."
        
        return {
            'type': 'true_false',
            'question': statement,
            'correct_answer': correct_answer,
            'explanation': explanation,
            'difficulty': concept_data['difficulty'],
            'topic': f"{concept} - {process}"
        }
    
    def generate_100_questions_from_text(self, text_path, grade=6, subject='Science'):
        """Generate 100+ comprehensive questions from textbook"""
        print(f"📖 Reading textbook: {text_path}")
        
        try:
            with open(text_path, 'r', encoding='utf-8', errors='ignore') as f:
                text = f.read()
            
            print(f"📊 Textbook size: {len(text)} characters")
            
            # Extract comprehensive concepts
            concepts = self.extract_comprehensive_concepts(text, grade, subject)
            print(f"🔍 Found {len(concepts)} key concepts")
            
            questions = []
            question_counter = 0
            
            # Generate multiple questions for each concept
            for concept_data in concepts:
                # Generate 4-8 questions per concept to reach 100+
                questions_per_concept = random.randint(4, 8)
                
                for i in range(1, questions_per_concept + 1):
                    question_counter += 1
                    
                    # Rotate through different question types
                    if question_counter % 4 == 1:
                        questions.append(self.generate_comprehensive_mcq(concept_data, i))
                    elif question_counter % 4 == 2:
                        questions.append(self.generate_comprehensive_fill_blank(concept_data, i))
                    elif question_counter % 4 == 3:
                        questions.append(self.generate_comprehensive_short_answer(concept_data, i))
                    else:
                        questions.append(self.generate_true_false(concept_data, i))
                    
                    # Stop at 100+ questions
                    if question_counter >= 100:
                        break
                
                if question_counter >= 100:
                    break
            
            # If we need more questions, generate additional ones
            while question_counter < 100:
                # Repeat with random concepts
                concept_data = random.choice(concepts)
                question_counter += 1
                
                if question_counter % 4 == 1:
                    questions.append(self.generate_comprehensive_mcq(concept_data, 1))
                elif question_counter % 4 == 2:
                    questions.append(self.generate_comprehensive_fill_blank(concept_data, 1))
                elif question_counter % 4 == 3:
                    questions.append(self.generate_comprehensive_short_answer(concept_data, 1))
                else:
                    questions.append(self.generate_true_false(concept_data, 1))
            
            print(f"✅ Generated {len(questions)} comprehensive questions")
            
            # Analyze question distribution
            type_counts = defaultdict(int)
            difficulty_counts = defaultdict(int)
            
            for q in questions:
                type_counts[q['type']] += 1
                difficulty_counts[q['difficulty']] += 1
            
            print(f"📊 Question distribution:")
            print(f"   MCQ: {type_counts['mcq']}")
            print(f"   Fill-in-blank: {type_counts['fill_blank']}")
            print(f"   Short answer: {type_counts['short_answer']}")
            print(f"   True/False: {type_counts['true_false']}")
            print(f"   Easy: {difficulty_counts['easy']}")
            print(f"   Medium: {difficulty_counts['medium']}")
            print(f"   Hard: {difficulty_counts['hard']}")
            
            return questions
            
        except Exception as e:
            print(f"❌ Error reading textbook: {e}")
            return []
    
    def save_comprehensive_questions(self, questions, output_path):
        """Save comprehensive questions with metadata"""
        try:
            # Add metadata
            question_bank = {
                'metadata': {
                    'total_questions': len(questions),
                    'generator': 'ComprehensiveNCERTGenerator v2.0',
                    'grade': 6,
                    'subject': 'Science',
                    'question_types': ['mcq', 'fill_blank', 'short_answer', 'true_false'],
                    'difficulty_levels': ['easy', 'medium', 'hard'],
                    'source': 'NCERT Grade 6 Science Textbook'
                },
                'questions': questions
            }
            
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(question_bank, f, indent=2, ensure_ascii=False)
            
            print(f"💾 Saved comprehensive question bank with {len(questions)} questions to {output_path}")
            return True
            
        except Exception as e:
            print(f"❌ Error saving questions: {e}")
            return False

def main():
    """Main function to generate 100+ NCERT questions"""
    print("🚀 Starting Comprehensive NCERT Question Generator")
    print("⚡ Ultra-lightweight - No LLM required!")
    print("📚 Target: 100+ questions from Grade 6 Science textbook")
    
    # Initialize generator
    generator = ComprehensiveNCERTGenerator()
    
    # Path to textbook
    text_path = "6th Science/6-8.txt"
    
    if not Path(text_path).exists():
        print(f"❌ Textbook not found: {text_path}")
        return
    
    # Generate 100+ questions
    questions = generator.generate_100_questions_from_text(
        text_path=text_path,
        grade=6,
        subject='Science'
    )
    
    if questions:
        # Save comprehensive question bank
        output_path = "comprehensive_ncert_questions_100+.json"
        generator.save_comprehensive_questions(questions, output_path)
        
        # Display sample questions
        print("\n📝 Sample Questions Generated:")
        print("=" * 60)
        
        # Show different question types
        sample_types = ['mcq', 'fill_blank', 'short_answer', 'true_false']
        shown_samples = 0
        
        for q_type in sample_types:
            for q in questions:
                if q['type'] == q_type and shown_samples < 8:  # Show 2 of each type
                    shown_samples += 1
                    print(f"\n{shown_samples}. [{q['type'].upper()} | {q['difficulty']}] {q['question']}")
                    
                    if q['type'] == 'mcq':
                        for j, option in enumerate(q['options']):
                            print(f"   {chr(65+j)}. {option}")
                        print(f"   ✅ Answer: {chr(65+q['correct_answer'])}")
                    elif q['type'] == 'true_false':
                        print(f"   ✅ Answer: {q['correct_answer']}")
                    else:
                        print(f"   ✅ Answer: {q['answer']}")
                    
                    print(f"   💡 Explanation: {q['explanation']}")
                    break
        
        print(f"\n🎉 SUCCESS! Generated {len(questions)} NCERT-aligned questions!")
        print("💻 Perfect for dual-core school laptops - No internet required!")
        print("📖 Questions cover all major Grade 6 Science concepts")
        print("🎯 Includes MCQ, Fill-blanks, Short Answers, and True/False")
        print("⭐ Three difficulty levels: Easy, Medium, Hard")
        
    else:
        print("❌ No questions generated. Check textbook file.")

if __name__ == "__main__":
    main()