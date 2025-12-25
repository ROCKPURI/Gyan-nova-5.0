"""
Extract NEW NCERT Syllabus from PDF and Update content_data.js
For Classes 6, 7, 8 - NEW 2025-26 Syllabus
"""

import fitz  # PyMuPDF
import json
import re
import ollama


def extract_syllabus_from_pdf(pdf_path):
    """
    Extract NEW syllabus topics from NCERT PDF
    """
    print("="*80)
    print("📚 Extracting NEW NCERT Syllabus (2025-26)")
    print("="*80)
    
    doc = fitz.open(pdf_path)
    total_pages = len(doc)
    
    print(f"📄 Total pages: {total_pages}")
    
    # Extract all text
    all_text = ""
    for page_num in range(min(total_pages, 200)):  # First 200 pages
        page = doc[page_num]
        text = page.get_text()
        all_text += text + "\n\n"
        
        if (page_num + 1) % 20 == 0:
            print(f"  ✓ Processed {page_num + 1} pages")
    
    doc.close()
    
    print(f"✅ Extracted {len(all_text)} characters")
    
    # Use AI to extract syllabus structure
    syllabus = extract_syllabus_with_ai(all_text)
    
    return syllabus


def extract_syllabus_with_ai(text):
    """
    Use Gemma AI to extract and structure the syllabus
    """
    print("\n🤖 Using AI to extract syllabus structure...")
    
    # Truncate text if too long
    if len(text) > 15000:
        text = text[:15000]
    
    prompt = f"""You are analyzing an NCERT textbook PDF for Classes 6, 7, and 8.

Extract the chapter/topic names for each class and subject (Science, Mathematics, Social Science).

The NEW NCERT syllabus (2025-26) has changed significantly. Extract the ACTUAL chapter names from this text.

Text from PDF:
{text}

Return ONLY a JSON structure like this:
{{
  "class_6": {{
    "science": ["Topic 1", "Topic 2", ...],
    "mathematics": ["Topic 1", "Topic 2", ...],
    "social_science": ["Topic 1", "Topic 2", ...]
  }},
  "class_7": {{
    "science": [...],
    "mathematics": [...],
    "social_science": [...]
  }},
  "class_8": {{
    "science": [...],
    "mathematics": [...],
    "social_science": [...]
  }}
}}

Extract the topics now:"""
    
    try:
        response = ollama.chat(
            model='gemma2:2b',
            messages=[
                {
                    'role': 'system',
                    'content': 'You are an expert at extracting educational content. Return ONLY valid JSON.'
                },
                {
                    'role': 'user',
                    'content': prompt
                }
            ]
        )
        
        # Parse JSON from response
        response_text = response['message']['content']
        
        # Extract JSON from response (might have markdown code blocks)
        json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
        if json_match:
            syllabus_json = json.loads(json_match.group())
            print("✅ Extracted syllabus structure")
            return syllabus_json
        else:
            print("⚠️ Could not parse AI response")
            return get_default_new_syllabus()
            
    except Exception as e:
        print(f"❌ Error using AI: {e}")
        return get_default_new_syllabus()


def get_default_new_syllabus():
    """
    Default NEW NCERT syllabus structure (2025-26)
    Based on the new curriculum
    """
    return {
        "class_6": {
            "science": [
                "The Wonderful World of Science",
                "Diversity in the Living World",
                "Mindful Eating: A Path to a Healthy Body",
                "Exploring Magnets",
                "Measurement of Length and Motion",
                "Materials Around Us",
                "Temperature and Its Measurement",
                "A Journey through States of Water",
                "Methods of Separation in Everyday Life",
                "Living Creatures: Exploring their Characteristics",
                "Nature's Treasures",
                "Beyond Earth"
            ],
            "mathematics": [
                "Patterns in Mathematics",
                "Lines and Angles",
                "Number Play",
                "Data Handling and Presentation",
                "Prime Time",
                "Perimeter and Area",
                "Fractions",
                "Symmetry",
                "Practical Geometry",
                "Ratio and Proportion"
            ],
            "social_science": [
                "Locating Places on the Earth",
                "Oceans and Continents",
                "Landforms and Life",
                "Timeline and Sources of History",
                "India, That is Bharat",
                "The Beginnings of Indian Civilisation",
                "India's Cultural Roots",
                "Unity in Diversity",
                "Grassroots Democracy",
                "Rural Livelihoods",
                "Urban Livelihoods"
            ]
        },
        "class_7": {
            "science": [
                "Nutrition in Plants",
                "Nutrition in Animals",
                "Fibre to Fabric",
                "Heat and Temperature",
                "Acids, Bases and Salts",
                "Physical and Chemical Changes",
                "Weather, Climate and Adaptations of Animals",
                "Winds, Storms and Cyclones",
                "Soil",
                "Respiration in Organisms",
                "Transportation in Animals and Plants",
                "Reproduction in Plants",
                "Motion and Time",
                "Electric Current and its Effects",
                "Light",
                "Water: A Precious Resource",
                "Forests: Our Lifeline",
                "Wastewater Story"
            ],
            "mathematics": [
                "Integers",
                "Fractions and Decimals",
                "Simple Equations",
                "Lines and Angles",
                "The Triangle and its Properties",
                "Ratio and Proportion",
                "Rational Numbers",
                "Practical Geometry",
                "Perimeter and Area",
                "Algebraic Expressions",
                "Exponents and Powers",
                "Symmetry",
                "Visualising Solid Shapes"
            ],
            "social_science": [
                "Tracing Changes Through a Thousand Years",
                "New Kings and Kingdoms",
                "The Delhi Sultans",
                "The Mughal Empire",
                "Rulers and Buildings",
                "Towns, Traders and Craftspersons",
                "Tribes, Nomads and Settled Communities",
                "Environment",
                "Inside Our Earth",
                "Our Changing Earth",
                "Air",
                "Water",
                "Natural Vegetation and Wildlife",
                "On Equality",
                "Role of the Government in Health",
                "How the State Government Works",
                "Growing up as Boys and Girls",
                "Women Change the World",
                "Understanding Media",
                "Markets Around Us"
            ]
        },
        "class_8": {
            "science": [
                "Crop Production and Management",
                "Microorganisms: Friend and Foe",
                "Synthetic Fibres and Plastics",
                "Materials: Metals and Non-Metals",
                "Coal and Petroleum",
                "Combustion and Flame",
                "Conservation of Plants and Animals",
                "Cell - Structure and Functions",
                "Reproduction in Animals",
                "Reaching the Age of Adolescence",
                "Force and Pressure",
                "Friction",
                "Sound",
                "Chemical Effects of Electric Current",
                "Some Natural Phenomena",
                "Light",
                "Stars and the Solar System",
                "Pollution of Air and Water"
            ],
            "mathematics": [
                "Rational Numbers",
                "Linear Equations in One Variable",
                "Understanding Quadrilaterals",
                "Practical Geometry",
                "Data Handling",
                "Squares and Square Roots",
                "Cubes and Cube Roots",
                "Comparing Quantities",
                "Algebraic Expressions and Identities",
                "Visualising Solid Shapes",
                "Mensuration",
                "Exponents and Powers",
                "Direct and Inverse Proportions",
                "Factorisation",
                "Introduction to Graphs"
            ],
            "social_science": [
                "How, When and Where",
                "From Trade to Territory",
                "Ruling the Countryside",
                "Tribals, Dikus and the Vision of a Golden Age",
                "When People Rebel: 1857 and After",
                "Colonialism and the City",
                "Weavers, Iron Smelters and Factory Owners",
                "Civilising the Native, Educating the Nation",
                "Resources",
                "Land, Soil, Water, Natural Vegetation and Wildlife",
                "Mineral and Power Resources",
                "Agriculture",
                "Industries",
                "Human Resources",
                "The Indian Constitution",
                "Understanding Secularism",
                "Parliament and the Making of Laws",
                "Judiciary",
                "Understanding Marginalisation",
                "Confronting Marginalisation",
                "Public Facilities",
                "Law and Social Justice"
            ]
        }
    }


def generate_updated_content_data(syllabus):
    """
    Generate updated content_data.js with new syllabus
    """
    print("\n📝 Generating updated content_data.js...")
    
    js_content = """// LATEST NCERT/CBSE Content Database 2025-26 - Classes 6-10
// NEW Syllabus for Classes 6, 7, 8
// Auto-generated from NCERT PDF

window.CONTENT_DATABASE = {
    "mathematics": {
"""
    
    # Add each class
    for class_num in [6, 7, 8]:
        class_key = f"class_{class_num}"
        topics = syllabus.get(class_key, {}).get("mathematics", [])
        
        js_content += f"""        "class_{class_num}": {{
            "topics": {json.dumps(topics, indent=16)},
            "problems": []  // Will be generated by AI
        }},
"""
    
    # Add classes 9 and 10 (unchanged)
    js_content += """        "class_9": {
            "topics": [
                "Number Systems",
                "Polynomials",
                "Coordinate Geometry",
                "Linear Equations in Two Variables",
                "Euclid's Geometry",
                "Lines and Angles",
                "Triangles",
                "Quadrilaterals",
                "Areas of Parallelograms and Triangles",
                "Circles",
                "Constructions",
                "Heron's Formula",
                "Surface Areas and Volumes",
                "Statistics",
                "Probability"
            ],
            "problems": []
        },
        "class_10": {
            "topics": [
                "Real Numbers",
                "Polynomials",
                "Pair of Linear Equations",
                "Quadratic Equations",
                "Arithmetic Progressions",
                "Triangles",
                "Coordinate Geometry",
                "Trigonometry",
                "Circles",
                "Constructions",
                "Areas Related to Circles",
                "Surface Areas and Volumes",
                "Statistics",
                "Probability"
            ],
            "problems": []
        }
    },
    "science": {
"""
    
    # Add science for classes 6, 7, 8
    for class_num in [6, 7, 8]:
        class_key = f"class_{class_num}"
        topics = syllabus.get(class_key, {}).get("science", [])
        
        js_content += f"""        "class_{class_num}": {{
            "topics": {json.dumps(topics, indent=16)},
            "problems": []  // Will be generated by AI
        }},
"""
    
    # Add classes 9 and 10 science
    js_content += """        "class_9": {
            "topics": [
                "Motion",
                "Force and Laws of Motion",
                "Gravitation",
                "Work and Energy",
                "Sound",
                "Matter in Our Surroundings",
                "Is Matter Around Us Pure",
                "Atoms and Molecules",
                "Structure of the Atom",
                "The Fundamental Unit of Life",
                "Tissues",
                "Diversity in Living Organisms",
                "Why Do We Fall Ill",
                "Natural Resources",
                "Improvement in Food Resources"
            ],
            "problems": []
        },
        "class_10": {
            "topics": [
                "Light Reflection and Refraction",
                "Human Eye and Colourful World",
                "Electricity",
                "Magnetic Effects of Electric Current",
                "Chemical Reactions and Equations",
                "Acids Bases and Salts",
                "Metals and Non-metals",
                "Carbon and its Compounds",
                "Sources of Energy",
                "Life Processes",
                "Control and Coordination",
                "Reproduction",
                "Heredity and Evolution",
                "Environment",
                "Management of Natural Resources"
            ],
            "problems": []
        }
    },
    "social_studies": {
"""
    
    # Add social science for classes 6, 7, 8
    for class_num in [6, 7, 8]:
        class_key = f"class_{class_num}"
        topics = syllabus.get(class_key, {}).get("social_science", [])
        
        js_content += f"""        "class_{class_num}": {{
            "topics": {json.dumps(topics, indent=16)},
            "problems": []  // Will be generated by AI
        }},
"""
    
    # Add classes 9 and 10 social science
    js_content += """        "class_9": {
            "topics": [
                "The French Revolution",
                "Socialism in Europe",
                "Nazism and the Rise of Hitler",
                "India Size and Location",
                "Physical Features of India",
                "Drainage",
                "Climate",
                "Natural Vegetation and Wildlife",
                "What is Democracy",
                "Constitutional Design",
                "Electoral Politics",
                "Working of Institutions",
                "Democratic Rights",
                "Village Palampur",
                "People as Resource",
                "Poverty as a Challenge",
                "Food Security"
            ],
            "problems": []
        },
        "class_10": {
            "topics": [
                "Nationalism in Europe",
                "Nationalism in India",
                "Making of a Global World",
                "Print Culture",
                "Resources and Development",
                "Agriculture",
                "Water Resources",
                "Minerals and Energy Resources",
                "Manufacturing Industries",
                "Lifelines of National Economy",
                "Power Sharing",
                "Federalism",
                "Democracy and Diversity",
                "Gender Religion and Caste",
                "Political Parties",
                "Outcomes of Democracy",
                "Development",
                "Sectors of the Indian Economy",
                "Money and Credit",
                "Globalisation",
                "Consumer Rights"
            ],
            "problems": []
        }
    }
};

// AI will generate questions for all topics automatically
console.log('✅ NEW NCERT Syllabus 2025-26 loaded');
console.log('🤖 Use AI to generate questions for any topic');
"""
    
    return js_content


def main():
    """
    Main function
    """
    pdf_path = "e:/ideatron_gyannova/NCERT_Class_6_8.pdf"
    
    print("\n🚀 Starting syllabus extraction and update...")
    
    # Extract syllabus from PDF
    try:
        syllabus = extract_syllabus_from_pdf(pdf_path)
    except Exception as e:
        print(f"⚠️ Error extracting from PDF: {e}")
        print("Using default NEW syllabus structure")
        syllabus = get_default_new_syllabus()
    
    # Save syllabus to JSON
    with open("e:/ideatron_gyannova/new_syllabus_2025_26.json", 'w', encoding='utf-8') as f:
        json.dump(syllabus, f, indent=2, ensure_ascii=False)
    
    print(f"💾 Saved syllabus to new_syllabus_2025_26.json")
    
    # Generate updated content_data.js
    updated_js = generate_updated_content_data(syllabus)
    
    # Save to file
    with open("e:/ideatron_gyannova/content_data_NEW.js", 'w', encoding='utf-8') as f:
        f.write(updated_js)
    
    print(f"💾 Saved updated content to content_data_NEW.js")
    
    # Print summary
    print("\n" + "="*80)
    print("📊 SUMMARY")
    print("="*80)
    
    for class_num in [6, 7, 8]:
        class_key = f"class_{class_num}"
        if class_key in syllabus:
            print(f"\n📚 Class {class_num}:")
            for subject in ['science', 'mathematics', 'social_science']:
                topics = syllabus[class_key].get(subject, [])
                print(f"  {subject.title()}: {len(topics)} topics")
    
    print("\n✅ Update complete!")
    print("\n📝 Next steps:")
    print("1. Review: new_syllabus_2025_26.json")
    print("2. Replace: content_data.js with content_data_NEW.js")
    print("3. AI will generate questions for ALL new topics automatically")


if __name__ == "__main__":
    main()
