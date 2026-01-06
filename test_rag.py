import requests
import time
import os

BASE_URL = "http://localhost:8000"

def test_rag():
    # 1. Wait for server
    print("Waiting for server...")
    for _ in range(10):
        try:
            requests.get(f"{BASE_URL}/docs")
            break
        except:
            time.sleep(2)
    else:
        print("Server not started!")
        return

    # 2. Upload File
    print("Uploading file...")
    # Using the dummy_sop.txt we just created
    files = {'file': ('dummy_sop.txt', open('dummy_sop.txt', 'rb'), 'text/plain')}
    params = {'context_type': 'SOP'}
    response = requests.post(f"{BASE_URL}/upload", files=files, params=params)
    print("Upload response:", response.json())

    # 3. Query
    print("Querying...")
    # Asking the specific question the user reported
    query_params = {'prompt': 'things to remember in pre deployment'}
    response = requests.post(f"{BASE_URL}/query", params=query_params)
    print("Query response:", response.json())

if __name__ == "__main__":
    test_rag()
