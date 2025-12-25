import requests
import time

print("="*80)
print("🔍 Gyaannova Service Health Check")
print("="*80)

services = {
    "Frontend": "http://localhost:3000",
    "AI Tutor": "http://localhost:5000/api/health",
    "Question Generator": "http://localhost:5001/api/health"
}

print("\nChecking services...\n")

for name, url in services.items():
    try:
        response = requests.get(url, timeout=2)
        if response.status_code == 200:
            print(f"✅ {name:20} - RUNNING - {url}")
        else:
            print(f"⚠️  {name:20} - ERROR {response.status_code} - {url}")
    except requests.exceptions.ConnectionError:
        print(f"❌ {name:20} - NOT RUNNING - {url}")
    except Exception as e:
        print(f"❌ {name:20} - ERROR: {str(e)[:40]}")

print("\n" + "="*80)
print("💡 If any service is NOT RUNNING, restart with: restart_all.bat")
print("="*80)
