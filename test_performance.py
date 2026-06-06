import time
import requests

# CHANGE THIS TO YOUR DEPLOYED URL
BASE_URL = "https://placement-portal-application-4-xcha.onrender.com"

# List of endpoints to test
endpoints = [
    "/",
    "/login",
    "/dashboard/admin",
    "/admin/companies",
    "/admin/students", 
    "/admin/drives",
    "/admin/applications",
    "/details",
]

print("=" * 50)
print("API Response Time Test")
print(f"Testing: {BASE_URL}")
print("=" * 50)
print()

for endpoint in endpoints:
    url = f"{BASE_URL}{endpoint}"
    
    # Measure response time
    start = time.time()
    try:
        response = requests.get(url, timeout=10)
        end = time.time()
        ms = (end - start) * 1000
        
        # Print result
        status_symbol = "✅" if response.status_code == 200 else "⚠️"
        print(f"{status_symbol} {endpoint:30} {ms:>6.0f}ms  (Status: {response.status_code})")
        
    except requests.exceptions.Timeout:
        print(f"❌ {endpoint:30} TIMEOUT (took more than 10 seconds)")
    except requests.exceptions.ConnectionError:
        print(f"❌ {endpoint:30} CONNECTION FAILED (site may be down)")
    except Exception as e:
        print(f"❌ {endpoint:30} ERROR: {str(e)[:50]}")

print()
print("=" * 50)
print("Test Complete")