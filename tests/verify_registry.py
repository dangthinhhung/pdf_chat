import requests
import time

API_BASE = "http://localhost:4444/v1"

def test_registry():
    print("\n[Testing File Registry]")
    
    # 1. Clear
    requests.post(f"{API_BASE}/clear_all")
    
    # 2. Upload
    print("Uploading test_doc.pdf...")
    with open("test_doc.pdf", "rb") as f:
        res = requests.post(f"{API_BASE}/upload", files={"file": f})
        if not res.ok:
            print(f"Upload failed: {res.text}")
            return False
        file_id = res.json()["file_id"]
        print(f"Uploaded file_id: {file_id}")

    # 3. List
    print("Listing files...")
    res = requests.get(f"{API_BASE}/files")
    if not res.ok:
        print(f"List failed: {res.text}")
        return False
        
    files = res.json()["files"]
    print(f"Files found: {len(files)}")
    
    found = False
    for f in files:
        print(f"- {f['filename']} ({f['file_id']})")
        if f['file_id'] == file_id:
            found = True
            
    if found:
        print("Registry Test Passed!")
        return True
    else:
        print("Registry Test Failed: File not found in list.")
        return False

if __name__ == "__main__":
    if test_registry():
        exit(0)
    else:
        exit(1)
