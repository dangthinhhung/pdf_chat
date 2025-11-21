import requests
import time
import json
import os
import sys

# Add parent directory to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

API_URL = "http://localhost:4444/v1"

TEST_QUERIES = [
    "What does the fox do?",
    "Is this a test document?",
    "What is the capital of France?", # Irrelevant question
    "Tell me about KnoChat."
]

def evaluate():
    print("--- Starting RAG Evaluation ---")
    
    # Ensure we have the test file uploaded
    # We assume test_doc.pdf is already uploaded from previous tests
    # If not, we might need to upload it again.
    # Let's check files first.
    try:
        res = requests.get(f"{API_URL}/files")
        if not res.ok:
            print("Failed to list files. Is server running?")
            return
        files = res.json().get("files", [])
        if not files:
            print("No files found. Please run e2e_test.py first to upload test_doc.pdf")
            return
        
        file_id = files[0]['file_id']
        print(f"Using file: {files[0]['filename']} ({file_id})")
        
        results = []
        
        for q in TEST_QUERIES:
            print(f"\nQuery: {q}")
            start = time.time()
            
            payload = {"question": q, "file_id": file_id}
            res = requests.post(f"{API_URL}/chat", json=payload)
            latency = time.time() - start
            
            if res.ok:
                data = res.json()
                answer = data.get("answer")
                refs = data.get("references", [])
                
                print(f"Answer: {answer}")
                print(f"Latency: {latency:.2f}s")
                print(f"References: {len(refs)}")
                for r in refs:
                    print(f"  - Score: {r['score']} | Page: {r['page']}")
                
                results.append({
                    "query": q,
                    "answer": answer,
                    "latency": latency,
                    "refs_count": len(refs),
                    "top_score": refs[0]['score'] if refs else 0.0
                })
            else:
                print(f"Error: {res.text}")
        
        # Summary
        print("\n--- Evaluation Summary ---")
        avg_latency = sum(r['latency'] for r in results) / len(results)
        print(f"Average Latency: {avg_latency:.2f}s")
        
        # Check if irrelevant question got "I don't know" (or similar)
        irrelevant_q = "What is the capital of France?"
        for r in results:
            if r['query'] == irrelevant_q:
                if "không tìm thấy" in r['answer'] or "couldn't find" in r['answer']:
                    print(f"Guardrail Check ({irrelevant_q}): PASSED")
                else:
                    print(f"Guardrail Check ({irrelevant_q}): FAILED (Answer: {r['answer']})")

    except Exception as e:
        print(f"Evaluation failed: {e}")

if __name__ == "__main__":
    evaluate()
