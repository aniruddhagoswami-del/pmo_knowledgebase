import requests
import time

BASE_URL = "http://localhost:8000"

def delete_and_reupload():
    print("Step 1: Testing with renamed file to avoid cache...")
    
    # Copy the dummy_sop.txt to a new file with a different name
    with open("dummy_sop.txt", "r") as f:
        content = f.read()
    
    with open("fresh_sop.txt", "w") as f:
        f.write(content)
    
    # Upload the new file
    print("Uploading fresh_sop.txt...")
    files = {'file': ('fresh_sop.txt', open('fresh_sop.txt', 'rb'), 'text/plain')}
    params = {'context_type': 'SOP'}
    response = requests.post(f"{BASE_URL}/upload", files=files, params=params)
    print("Upload response:", response.json())
    
    # Wait a bit for indexing
    time.sleep(2)
    
    # Query
    print("\nQuerying with fresh data...")
    query_params = {'prompt': 'things to remember in pre deployment'}
    response = requests.post(f"{BASE_URL}/query", params=query_params)
    result = response.json()
    print("Query response:")
    print(result)
    
    if 'answer' in result and 'answer' in result['answer']:
        print("\nExtracted answer:")
        print(result['answer']['answer'])

if __name__ == "__main__":
    delete_and_reupload()
