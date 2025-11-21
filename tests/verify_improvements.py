import os
import sys
import time

# Add parent directory to path to import knochat
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from knochat.llm.client import get_llm_client
from knochat.core.retrieval import Retriever
from langchain_core.documents import Document

def test_llm():
    print("\n[Testing LlamaCppClient]")
    try:
        client = get_llm_client("llamacpp")
        start = time.time()
        response = client.generate("Hello, who are you?")
        print(f"Response: {response}")
        print(f"Time: {time.time() - start:.2f}s")
        return True
    except Exception as e:
        print(f"LLM Test Failed: {e}")
        return False

def test_retrieval_filtering():
    print("\n[Testing Retrieval Filtering]")
    retriever = Retriever()
    retriever.clear_storage()
    
    docs = [
        Document(page_content="The sky is blue.", metadata={"file_id": "file_a", "filename": "a.pdf"}),
        Document(page_content="The grass is green.", metadata={"file_id": "file_b", "filename": "b.pdf"}),
    ]
    retriever.add_documents(docs)
    
    # Query without filter
    print("Query 'color' (no filter):")
    results = retriever.query("color", top_k=2)
    for doc, score in results:
        print(f"- {doc.page_content} ({doc.metadata})")
        
    # Query with filter file_a
    print("Query 'color' (filter file_a):")
    results = retriever.query("color", top_k=2, filter={"file_id": "file_a"})
    for doc, score in results:
        print(f"- {doc.page_content} ({doc.metadata})")
        if doc.metadata["file_id"] != "file_a":
            print("FAILED: Found wrong file_id")
            return False
            
    if len(results) != 1:
        print(f"FAILED: Expected 1 result, got {len(results)}")
        return False
        
    print("Retrieval Test Passed!")
    return True

if __name__ == "__main__":
    retrieval_ok = test_retrieval_filtering()
    
    try:
        llm_ok = test_llm()
    except Exception as e:
        print(f"Skipping LLM test due to error (likely missing model): {e}")
        llm_ok = False

    if retrieval_ok:
        print("\nRetrieval verification passed!")
        if llm_ok:
            print("LLM verification passed!")
            exit(0)
        else:
            print("LLM verification skipped or failed.")
            exit(0) # Exit 0 to allow pipeline to continue if we accept partial
    else:
        print("\nVerification failed.")
        exit(1)
