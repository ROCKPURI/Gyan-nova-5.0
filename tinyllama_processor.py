
import os
import json
import re
from ollama import Client

class TinyLlamaProcessor:
    def __init__(self, model_name='tinyllama'):
        self.client = Client()
        self.model_name = model_name
        self.dataset_path = 'MEGA_QUESTION_BANK_6_TO_10.json'
        # Load existing bank
        self.mega_bank = {}
        if os.path.exists(self.dataset_path):
            with open(self.dataset_path, 'r', encoding='utf-8') as f:
                self.mega_bank = json.load(f)

    def generate_questions(self, text, subject, grade):
        prompt = f"""
        Extract 3 high-quality MCQs from this Class {grade} {subject} text.
        Format:
        Q: [Question]
        A: [Opt A]
        B: [Opt B]
        C: [Opt C]
        D: [Opt D]
        Ans: [A/B/C/D]
        Exp: [Why]
        
        Text: {text[:1500]}
        """
        try:
            response = self.client.generate(model=self.model_name, prompt=prompt)
            return response['response']
        except:
            return ""

    def parse_response(self, text):
        questions = []
        blocks = re.split(r'Q:', text)
        for block in blocks[1:]:
            try:
                q_text = block.split('A:')[0].strip()
                opts = re.findall(r'([A-D]):\s*(.+)', block)
                ans = re.search(r'Ans:\s*([A-D])', block)
                exp = re.search(r'Exp:\s*(.+)', block, re.S)
                
                if q_text and len(opts) == 4 and ans:
                    questions.append({
                        "question": q_text,
                        "options": [o[1].strip() for o in opts],
                        "answer": [o[1].strip() for o in opts if o[0] == ans.group(1)][0],
                        "explanation": exp.group(1).strip() if exp else "",
                        "source": "TinyLlama"
                    })
            except: continue
        return questions

    def run(self):
        targets = {
            '6th Science': ('Science', '6'),
            '6th Social': ('Social Studies', '6'),
            'dataset': ('General', '10')
        }
        
        for folder, (subject, grade) in targets.items():
            if not os.path.exists(folder): continue
            print(f"📁 Processing {folder}...")
            
            for root, _, files in os.walk(folder):
                for file in files:
                    if file.endswith('.txt'):
                        path = os.path.join(root, file)
                        print(f"  📄 File: {file}")
                        with open(path, 'r', encoding='utf-8', errors='ignore') as f:
                            content = f.read()
                        
                        # Just take a few chunks per file for speed
                        chunks = [content[i:i+1500] for i in range(0, min(len(content), 4500), 1500)]
                        for chunk in chunks:
                            raw = self.generate_questions(chunk, subject, grade)
                            qs = self.parse_response(raw)
                            if qs:
                                if grade not in self.mega_bank: self.mega_bank[grade] = {}
                                if subject not in self.mega_bank[grade]: self.mega_bank[grade][subject] = []
                                self.mega_bank[grade][subject].extend(qs)
                                print(f"    ⭐ Added {len(qs)} questions")
                        
                        # Save often
                        with open(self.dataset_path, 'w', encoding='utf-8') as f:
                            json.dump(self.mega_bank, f, indent=2)

if __name__ == "__main__":
    TinyLlamaProcessor().run()
