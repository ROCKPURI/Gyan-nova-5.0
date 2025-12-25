"""
Test script for Gemma integration
Run this to verify Ollama and Gemma 2 are working correctly
"""

import sys
import os

print("="*80)
print("🧪 Gyaannova - Gemma Integration Test")
print("="*80)

# Test 1: Check if ollama package is installed
print("\n[Test 1] Checking Python packages...")
try:
    import ollama
    print("✅ ollama package installed")
except ImportError:
    print("❌ ollama package not found")
    print("   Install with: pip install ollama")
    sys.exit(1)

try:
    import fitz  # PyMuPDF
    print("✅ PyMuPDF package installed")
except ImportError:
    print("⚠️  PyMuPDF not installed (needed for PDF extraction)")
    print("   Install with: pip install PyMuPDF")

try:
    import flask
    print("✅ Flask package installed")
except ImportError:
    print("⚠️  Flask not installed (needed for backend API)")
    print("   Install with: pip install flask flask-cors")

# Test 2: Check if Ollama is running
print("\n[Test 2] Checking Ollama connection...")
try:
    models_response = ollama.list()
    print("✅ Ollama is running")
    
    # Handle both old and new versions of the ollama library
    models_list = []
    if hasattr(models_response, 'models'):
        models_list = models_response.models
    elif isinstance(models_response, dict) and 'models' in models_response:
        models_list = models_response['models']
    elif isinstance(models_response, list):
        models_list = models_response
        
    print(f"   Available models: {len(models_list)}")
    
    if models_list:
        print("\n   Installed models:")
        for model in models_list:
            # Handle both objects and dictionaries
            if hasattr(model, 'model'):
                model_name = model.model
                size = getattr(model, 'size', 0) / (1024**3)
            elif isinstance(model, dict):
                model_name = model.get('name', model.get('model', 'unknown'))
                size = model.get('size', 0) / (1024**3)
            else:
                model_name = str(model)
                size = 0
            print(f"   - {model_name} ({size:.2f} GB)")
except Exception as e:
    print(f"❌ Cannot connect to Ollama: {e}")
    print("\n   Troubleshooting:")
    print("   1. Make sure Ollama is installed")
    print("   2. Check if Ollama is running")
    print("   3. Try running: ollama list")
    sys.exit(1)

# Test 3: Check if Gemma 3 is installed
print("\n[Test 3] Checking for Gemma 3 model...")
gemma_found = False
gemma_model = None

for model in models_list:
    if hasattr(model, 'model'):
        model_name = model.model
    elif isinstance(model, dict):
        model_name = model.get('name', model.get('model', ''))
    else:
        model_name = str(model)
        
    if 'gemma3:1b' in model_name or 'gemma3' in model_name:
        gemma_found = True
        gemma_model = model_name
        print(f"✅ Found Gemma 3: {model_name}")
        break

if not gemma_found:
    print("❌ Gemma 3 1B not found")
    print("\n   Install with: ollama pull gemma3:1b")
    sys.exit(1)

# Test 4: Test Gemma response
print("\n[Test 4] Testing Gemma AI response...")
test_question = "Explain photosynthesis in one sentence."

try:
    print(f"   Question: {test_question}")
    print("   Waiting for response...")
    
    response = ollama.chat(
        model=gemma_model,
        messages=[
            {
                'role': 'system',
                'content': 'You are a helpful tutor for Indian students. Keep answers concise.'
            },
            {
                'role': 'user',
                'content': test_question
            }
        ]
    )
    
    answer = response['message']['content']
    print(f"\n   ✅ Response received:")
    print(f"   {answer[:200]}...")  # Show first 200 chars
    
except Exception as e:
    print(f"   ❌ Error getting response: {e}")
    sys.exit(1)

# Test 5: Check for NCERT PDF
print("\n[Test 5] Checking for NCERT PDF...")
pdf_path = "e:/ideatron_gyannova/NCERT_Class_6_8.pdf"

if os.path.exists(pdf_path):
    size_mb = os.path.getsize(pdf_path) / (1024**2)
    print(f"✅ NCERT PDF found ({size_mb:.1f} MB)")
else:
    print(f"⚠️  NCERT PDF not found at {pdf_path}")
    print("   PDF extraction will not work without it")

# Test 6: Check for extracted knowledge base
print("\n[Test 6] Checking for extracted knowledge base...")
json_path = "e:/ideatron_gyannova/ncert_extracted_sample.json"
txt_path = "e:/ideatron_gyannova/ncert_extracted_sample.txt"

if os.path.exists(json_path):
    print(f"✅ Found extracted JSON: {json_path}")
elif os.path.exists(txt_path):
    print(f"✅ Found extracted TXT: {txt_path}")
else:
    print("⚠️  No extracted knowledge base found")
    print("   Run: python pdf_extractor.py")

# Final summary
print("\n" + "="*80)
print("📊 TEST SUMMARY")
print("="*80)
print("✅ All critical tests passed!")
print("\n🎯 Next Steps:")
print("1. Extract NCERT content: python pdf_extractor.py")
print("2. Start backend server: python gemma_tutor_backend.py")
print("3. Test API: http://localhost:5000/api/health")
print("\n💡 Example API call:")
print("""
import requests

response = requests.post('http://localhost:5000/api/ask', json={
    'question': 'What is photosynthesis?',
    'grade': 7,
    'topic': 'Science - Nutrition in Plants'
})

print(response.json()['answer'])
""")

print("\n🚀 Your Gyaannova AI Tutor is ready!")
print("="*80)
