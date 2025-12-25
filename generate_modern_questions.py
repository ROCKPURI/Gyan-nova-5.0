"""
Modern Question Bank Generator for Gyan Nova
Generates NCERT-aligned questions for Biology, Chemistry, and Physics (Classes 6-10)
Uses JSON format for better data organization
"""

import json
import random
from typing import List, Dict

# NCERT Curriculum Structure for Classes 6-10
CURRICULUM = {
    6: {
        "Biology": [
            "Diversity in the Living World",
            "Mindful Eating - Nutrition",
            "Living Creatures - Cells and Organisms",
            "Nature's Treasures - Biodiversity"
        ],
        "Chemistry": [
            "Materials Around Us",
            "States of Water",
            "Methods of Separation",
            "Changes Around Us"
        ],
        "Physics": [
            "Measurement of Length and Motion",
            "Exploring Magnets",
            "Temperature and Its Measurement",
            "Light, Shadows and Reflections",
            "Electricity and Circuits"
        ]
    },
    7: {
        "Biology": [
            "Nutrition in Plants",
            "Nutrition in Animals",
            "Respiration in Organisms",
            "Transportation in Animals and Plants",
            "Reproduction in Plants"
        ],
        "Chemistry": [
            "Acids, Bases and Salts",
            "Physical and Chemical Changes",
            "Fibre to Fabric"
        ],
        "Physics": [
            "Heat",
            "Motion and Time",
            "Electric Current and its Effects",
            "Light",
            "Weather, Climate and Adaptations"
        ]
    },
    8: {
        "Biology": [
            "Cell - Structure and Functions",
            "Reproduction in Animals",
            "Reaching the Age of Adolescence",
            "Microorganisms: Friend and Foe"
        ],
        "Chemistry": [
            "Synthetic Fibres and Plastics",
            "Materials: Metals and Non-Metals",
            "Coal and Petroleum",
            "Combustion and Flame"
        ],
        "Physics": [
            "Force and Pressure",
            "Friction",
            "Sound",
            "Chemical Effects of Electric Current",
            "Light",
            "Stars and The Solar System"
        ]
    },
    9: {
        "Biology": [
            "The Fundamental Unit of Life",
            "Tissues",
            "Diversity in Living Organisms",
            "Why Do We Fall Ill",
            "Natural Resources",
            "Improvement in Food Resources"
        ],
        "Chemistry": [
            "Matter in Our Surroundings",
            "Is Matter Around Us Pure",
            "Atoms and Molecules",
            "Structure of the Atom"
        ],
        "Physics": [
            "Motion",
            "Force and Laws of Motion",
            "Gravitation",
            "Work and Energy",
            "Sound"
        ]
    },
    10: {
        "Biology": [
            "Life Processes",
            "Control and Coordination",
            "How do Organisms Reproduce?",
            "Heredity and Evolution",
            "Our Environment",
            "Management of Natural Resources"
        ],
        "Chemistry": [
            "Chemical Reactions and Equations",
            "Acids, Bases and Salts",
            "Metals and Non-Metals",
            "Carbon and its Compounds",
            "Periodic Classification of Elements"
        ],
        "Physics": [
            "Light - Reflection and Refraction",
            "Human Eye and Colourful World",
            "Electricity",
            "Magnetic Effects of Electric Current",
            "Sources of Energy"
        ]
    }
}

# Question Templates with proper difficulty levels
QUESTION_TEMPLATES = {
    "Biology": {
        "The Fundamental Unit of Life": [
            {
                "question": "Who discovered the cell and in which year?",
                "options": ["Robert Hooke, 1665", "Leeuwenhoek, 1674", "Robert Brown, 1831", "Schleiden, 1838"],
                "answer": "Robert Hooke, 1665",
                "difficulty": 2,
                "solution": "Robert Hooke discovered cells in 1665 while examining a thin slice of cork under a microscope. He called them 'cells' because they reminded him of small rooms (cells) in a monastery.",
                "hint": "Think about who first observed cork under a microscope"
            },
            {
                "question": "Which organelle is known as the 'powerhouse of the cell'?",
                "options": ["Nucleus", "Mitochondria", "Ribosome", "Golgi apparatus"],
                "answer": "Mitochondria",
                "difficulty": 2,
                "solution": "Mitochondria are called the powerhouse of the cell because they produce ATP (adenosine triphosphate), which is the energy currency of the cell through cellular respiration.",
                "hint": "Think about which organelle produces energy"
            },
            {
                "question": "What is the function of the cell membrane?",
                "options": [
                    "Protein synthesis",
                    "Selective permeability and protection",
                    "Energy production",
                    "Genetic information storage"
                ],
                "answer": "Selective permeability and protection",
                "difficulty": 3,
                "solution": "The cell membrane is selectively permeable, meaning it controls what enters and exits the cell. It also provides protection and maintains cell shape.",
                "hint": "Think about the outer boundary of the cell"
            },
            {
                "question": "Which of the following is NOT a difference between prokaryotic and eukaryotic cells?",
                "options": [
                    "Presence of nucleus",
                    "Size of the cell",
                    "Presence of cell membrane",
                    "Presence of membrane-bound organelles"
                ],
                "answer": "Presence of cell membrane",
                "difficulty": 4,
                "solution": "Both prokaryotic and eukaryotic cells have cell membranes. The main differences are: eukaryotes have a nucleus and membrane-bound organelles, while prokaryotes don't.",
                "hint": "Think about what both types of cells have in common"
            }
        ],
        "Life Processes": [
            {
                "question": "What is the primary function of stomata in plants?",
                "options": [
                    "Photosynthesis",
                    "Gas exchange and transpiration",
                    "Water absorption",
                    "Food storage"
                ],
                "answer": "Gas exchange and transpiration",
                "difficulty": 3,
                "solution": "Stomata are tiny pores on the surface of leaves that allow gas exchange (CO₂ enters, O₂ exits) and water vapor loss through transpiration. They are controlled by guard cells.",
                "hint": "Think about the tiny pores on leaves"
            },
            {
                "question": "In humans, the process of breaking down glucose to release energy is called:",
                "options": ["Photosynthesis", "Respiration", "Digestion", "Excretion"],
                "answer": "Respiration",
                "difficulty": 2,
                "solution": "Cellular respiration is the process where glucose is broken down in the presence of oxygen to release energy (ATP), carbon dioxide, and water. Equation: C₆H₁₂O₆ + 6O₂ → 6CO₂ + 6H₂O + Energy",
                "hint": "Think about how cells produce energy"
            }
        ]
    },
    "Chemistry": {
        "Atoms and Molecules": [
            {
                "question": "What is the atomic number of an element?",
                "options": [
                    "Number of protons",
                    "Number of neutrons",
                    "Number of electrons",
                    "Sum of protons and neutrons"
                ],
                "answer": "Number of protons",
                "difficulty": 2,
                "solution": "The atomic number is the number of protons in the nucleus of an atom. It uniquely identifies an element. For example, all carbon atoms have 6 protons (atomic number = 6).",
                "hint": "Think about what makes each element unique"
            },
            {
                "question": "The molecular formula of water is H₂O. What does this tell us?",
                "options": [
                    "Water has 2 hydrogen atoms and 1 oxygen atom",
                    "Water has 1 hydrogen atom and 2 oxygen atoms",
                    "Water has equal hydrogen and oxygen",
                    "Water is a mixture"
                ],
                "answer": "Water has 2 hydrogen atoms and 1 oxygen atom",
                "difficulty": 2,
                "solution": "H₂O means each water molecule contains 2 hydrogen atoms bonded to 1 oxygen atom. The subscript number indicates how many atoms of that element are present.",
                "hint": "Read the subscripts in the formula"
            },
            {
                "question": "What is Avogadro's number?",
                "options": [
                    "6.022 × 10²³",
                    "6.022 × 10²²",
                    "3.14 × 10²³",
                    "1.6 × 10⁻¹⁹"
                ],
                "answer": "6.022 × 10²³",
                "difficulty": 3,
                "solution": "Avogadro's number (6.022 × 10²³) is the number of particles (atoms, molecules, ions) in one mole of a substance. It's a fundamental constant in chemistry.",
                "hint": "Think about the number of particles in one mole"
            }
        ],
        "Chemical Reactions and Equations": [
            {
                "question": "In a chemical equation, what does the arrow (→) represent?",
                "options": [
                    "Reversible reaction",
                    "Direction of reaction",
                    "Equilibrium",
                    "Catalyst"
                ],
                "answer": "Direction of reaction",
                "difficulty": 2,
                "solution": "The arrow (→) shows the direction of the reaction, pointing from reactants to products. A double arrow (⇌) indicates a reversible reaction.",
                "hint": "Think about which way the reaction proceeds"
            },
            {
                "question": "What type of reaction is: 2H₂ + O₂ → 2H₂O?",
                "options": [
                    "Decomposition",
                    "Combination/Synthesis",
                    "Displacement",
                    "Double displacement"
                ],
                "answer": "Combination/Synthesis",
                "difficulty": 3,
                "solution": "This is a combination reaction where two or more reactants combine to form a single product. Hydrogen and oxygen combine to form water.",
                "hint": "Think about how many products are formed"
            }
        ]
    },
    "Physics": {
        "Motion": [
            {
                "question": "What is the SI unit of speed?",
                "options": ["km/h", "m/s", "cm/s", "mph"],
                "answer": "m/s",
                "difficulty": 2,
                "solution": "The SI (International System) unit of speed is meters per second (m/s). Other units like km/h can be converted to m/s by multiplying by 5/18.",
                "hint": "Think about the standard international unit"
            },
            {
                "question": "The first equation of motion is:",
                "options": ["v = u + at", "s = ut + ½at²", "v² = u² + 2as", "s = vt"],
                "answer": "v = u + at",
                "difficulty": 3,
                "solution": "The first equation of motion is v = u + at, where v = final velocity, u = initial velocity, a = acceleration, t = time. It relates velocity, acceleration, and time.",
                "hint": "Think about the equation relating final velocity to initial velocity"
            },
            {
                "question": "If a body starts from rest and moves with uniform acceleration of 2 m/s², what will be its velocity after 5 seconds?",
                "options": ["5 m/s", "10 m/s", "15 m/s", "20 m/s"],
                "answer": "10 m/s",
                "difficulty": 4,
                "solution": "Using v = u + at, where u = 0 (starts from rest), a = 2 m/s², t = 5 s. Therefore, v = 0 + (2)(5) = 10 m/s",
                "hint": "Use the first equation of motion with u = 0"
            }
        ],
        "Electricity": [
            {
                "question": "Ohm's Law states that V = IR. What does 'R' represent?",
                "options": ["Resistance", "Reactance", "Reluctance", "Resonance"],
                "answer": "Resistance",
                "difficulty": 2,
                "solution": "In Ohm's Law (V = IR), R represents resistance measured in ohms (Ω). It shows that voltage is directly proportional to current when resistance is constant.",
                "hint": "Think about what opposes current flow"
            },
            {
                "question": "If a 10Ω resistor has 2A current flowing through it, what is the voltage across it?",
                "options": ["5V", "12V", "20V", "25V"],
                "answer": "20V",
                "difficulty": 3,
                "solution": "Using Ohm's Law: V = IR = 2A × 10Ω = 20V",
                "hint": "Apply Ohm's Law: V = IR"
            }
        ]
    }
}

def generate_question_bank(class_num: int) -> Dict:
    """Generate comprehensive question bank for a specific class"""
    question_bank = {
        "class": class_num,
        "subjects": {}
    }
    
    for subject, topics in CURRICULUM[class_num].items():
        question_bank["subjects"][subject] = {
            "name": subject,
            "icon": "🧬" if subject == "Biology" else ("⚗️" if subject == "Chemistry" else "⚛️"),
            "color": "green" if subject == "Biology" else ("purple" if subject == "Chemistry" else "indigo"),
            "topics": []
        }
        
        for topic in topics:
            topic_data = {
                "id": f"{subject[0].lower()}{class_num}_{len(question_bank['subjects'][subject]['topics']) + 1}",
                "name": topic,
                "difficulty": "medium",
                "questions": []
            }
            
            # Get questions from templates if available
            if subject in QUESTION_TEMPLATES and topic in QUESTION_TEMPLATES[subject]:
                topic_data["questions"] = QUESTION_TEMPLATES[subject][topic]
            else:
                # Generate placeholder questions
                topic_data["questions"] = generate_placeholder_questions(subject, topic, class_num)
            
            question_bank["subjects"][subject]["topics"].append(topic_data)
    
    return question_bank

def generate_placeholder_questions(subject: str, topic: str, class_num: int) -> List[Dict]:
    """Generate placeholder questions for topics without templates"""
    questions = []
    
    # Generate 3-5 questions per topic
    num_questions = random.randint(3, 5)
    
    for i in range(num_questions):
        question = {
            "id": f"{subject[0].lower()}{class_num}_q{i+1}",
            "type": "mcq",
            "difficulty": random.randint(2, 4),
            "question": f"Advanced question about {topic} (Class {class_num})",
            "options": ["Option A", "Option B", "Option C", "Option D"],
            "answer": "Option A",
            "solution": f"Detailed solution explaining the concept from {topic}",
            "hint": f"Think about the key concepts in {topic}",
            "tags": [topic.lower().replace(" ", "-"), f"class-{class_num}"]
        }
        questions.append(question)
    
    return questions

def main():
    """Generate question banks for all classes"""
    all_data = {
        "metadata": {
            "version": "2.0",
            "lastUpdated": "2025-12-18",
            "description": "Modern NCERT-aligned curriculum with separate Biology, Chemistry, and Physics",
            "totalClasses": 5,
            "classRange": "6-10"
        },
        "classes": {}
    }
    
    for class_num in range(6, 11):
        print(f"Generating questions for Class {class_num}...")
        all_data["classes"][str(class_num)] = generate_question_bank(class_num)
    
    # Save to JSON file
    output_file = "complete_science_subjects_data.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(all_data, f, indent=2, ensure_ascii=False)
    
    print(f"\n[SUCCESS] Successfully generated question bank!")
    print(f"[FILE] Saved to: {output_file}")
    print(f"\n[STATS] Statistics:")
    
    total_questions = 0
    for class_num in range(6, 11):
        class_questions = 0
        for subject in all_data["classes"][str(class_num)]["subjects"].values():
            for topic in subject["topics"]:
                class_questions += len(topic["questions"])
        total_questions += class_questions
        print(f"   Class {class_num}: {class_questions} questions")
    
    print(f"\n   Total: {total_questions} questions across all classes")

if __name__ == "__main__":
    main()
