import requests
import time
import sys
import os

API_URL = "http://localhost:4444/v1"

def wait_for_server(retries=30, delay=2):
    print("Waiting for server...")
    for i in range(retries):
        try:
            resp = requests.get(f"{API_URL}/health")
            if resp.status_code == 200:
                print("Server is ready!")
                return True
        except requests.exceptions.ConnectionError:
            pass
        time.sleep(delay)
    print("Server failed to start.")
    return False

def test_upload():
    print("\n[1] Testing Upload...")
    file_path = "test_doc.pdf"
    if not os.path.exists(file_path):
        print(f"File {file_path} not found.")
        return False
        
    with open(file_path, "rb") as f:
        files = {"file": f}
        resp = requests.post(f"{API_URL}/upload", files=files)
        
    if resp.status_code == 200:
        data = resp.json()
        print(f"Upload success: {data}")
        return True
    else:
        print(f"Upload failed: {resp.text}")
        return False

def test_chat():
    print("\n[2] Testing Chat...")
    payload = {"question": "What does the fox do?"}
    resp = requests.post(f"{API_URL}/chat", json=payload)
    
    if resp.status_code == 200:
        data = resp.json()
        print(f"Chat success: {data}")
        print(f"Answer: {data.get('answer')}")
        return True
    else:
        print(f"Chat failed: {resp.text}")
        return False

if __name__ == "__main__":
    if not wait_for_server():
        sys.exit(1)
        
    if not test_upload():
        sys.exit(1)
        
    if not test_chat():
        sys.exit(1)
        
    print("\n[SUCCESS] End-to-end workflow completed.")
