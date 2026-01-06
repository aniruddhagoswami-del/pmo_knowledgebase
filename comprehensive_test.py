import requests
import time

BASE_URL = "http://localhost:8000"

def comprehensive_test():
    print("=== COMPREHENSIVE RAG TEST ===\n")
    
    # Create a simple test file with clear structure
    test_content = """Standard Operating Procedure: Pre-Deployment Checklist
    
4.1 Pre-Deployment Steps:
- Ensure all code is committed to the 'main' branch
- Run the full regression test suite
- Create a backup of the production database
- Obtain sign-off from the Project Manager"""
    
    with open("test_predeploy.txt", "w") as f:
        f.write(test_content)
    
    print("Step 1: Uploading test file...")
    files = {'file': ('test_predeploy.txt', open('test_predeploy.txt', 'rb'), 'text/plain')}
    params = {'context_type': 'SOP'}
    response = requests.post(f"{BASE_URL}/upload", files=files, params=params)
    print(f"Upload response: {response.json()}\n")
    
    time.sleep(2)
    
    print("Step 2: Querying for pre-deployment steps...")
    query_params = {'prompt': 'what are the pre deployment steps'}
    response = requests.post(f"{BASE_URL}/query", params=query_params)
    result = response.json()
    
    print("Full response:")
    print(result)
    
    if 'answer' in result and 'answer' in result['answer']:
        print("\n=== EXTRACTED ANSWER ===")
        print(result['answer']['answer'])
        
        # Check if answer contains expected keywords
        answer_text = result['answer']['answer'].lower()
        keywords = ['commit', 'regression', 'backup', 'sign-off']
        missing = [k for k in keywords if k not in answer_text]
        
        if missing:
            print(f"\n⚠️  MISSING KEYWORDS: {missing}")
        else:
            print("\n✓ All expected keywords found in answer!")

if __name__ == "__main__":
    comprehensive_test()
