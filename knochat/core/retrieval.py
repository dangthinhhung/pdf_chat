import os
import shutil
from typing import List, Tuple
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from knochat.core.embedding import LangchainHalongEmbedder, HalongEmbedder
from configs.settings import settings
from rank_bm25 import BM25Okapi
from sentence_transformers import CrossEncoder

class Retriever:
    def __init__(self):
        self.embedder = HalongEmbedder()
        self.langchain_embedder = LangchainHalongEmbedder(self.embedder)
        self.vectorstore = None
        self.storage_path = str(settings.VECTOR_STORE_PATH)
        
        # Hybrid Search Components
        self.bm25 = None
        self.documents = [] # Keep track of documents for BM25
        
        # Reranker
        self.reranker = None
        if settings.ENABLE_RERANKER:
            try:
                self.reranker = CrossEncoder(settings.RERANKER_MODEL_NAME)
            except Exception as e:
                print(f"[Retriever] Failed to load reranker: {e}")

        self.load()

    def load(self) -> bool:
        if not os.path.exists(self.storage_path):
            return False
        try:
            self.vectorstore = FAISS.load_local(
                self.storage_path,
                self.langchain_embedder,
                allow_dangerous_deserialization=True
            )
            
            # Rebuild BM25 index from vectorstore documents
            if self.vectorstore and hasattr(self.vectorstore, 'docstore'):
                self.documents = list(self.vectorstore.docstore._dict.values())
                self._build_bm25()
                
            return True
        except Exception as e:
            print(f"[Retriever] Failed to load vectorstore: {e}")
            return False

    def _build_bm25(self):
        if not self.documents:
            return
        tokenized_corpus = [doc.page_content.split() for doc in self.documents]
        self.bm25 = BM25Okapi(tokenized_corpus)

    def add_documents(self, documents: List[Document]) -> int:
        if not documents:
            return 0
            
        if self.vectorstore is None:
            self.vectorstore = FAISS.from_documents(documents, self.langchain_embedder)
        else:
            self.vectorstore.add_documents(documents)
            
        self.vectorstore.save_local(self.storage_path)
        
        # Update BM25
        self.documents.extend(documents)
        self._build_bm25()
        
        return len(documents)

    def query(self, question: str, top_k: int = None, filter: dict = None) -> List[Tuple[Document, float]]:
        top_k = top_k or settings.TOP_K
        
        if self.vectorstore is None:
            if not self.load():
                return []
        
        # 1. Vector Search
        # FAISS (L2) returns squared Euclidean distance.
        # Normalized vectors: Cosine Sim = 1 - distance^2 / 2
        try:
            vector_results = self.vectorstore.similarity_search_with_score(question, k=top_k * 2, filter=filter)
        except TypeError:
            # Fallback manual filtering
            raw_results = self.vectorstore.similarity_search_with_score(question, k=top_k * 4)
            vector_results = self._manual_filter(raw_results, filter)[:top_k * 2]

        # Convert L2 distance to Cosine Similarity
        # score is d^2
        processed_vector_results = []
        for doc, score in vector_results:
            # Clamp score to avoid numerical issues
            d2 = min(score, 2.0)
            sim = 1 - d2 / 2
            processed_vector_results.append((doc, sim))
            
        # 2. BM25 Search (if available)
        bm25_results = []
        if self.bm25:
            tokenized_query = question.split()
            bm25_docs = self.bm25.get_top_n(tokenized_query, self.documents, n=top_k * 2)
            if filter:
                bm25_docs = [d for d in bm25_docs if self._check_filter(d, filter)]
            # BM25 scores are not comparable to Cosine, so we don't use them for final ranking unless reranker is off
            # We just use them as candidates.
            bm25_results = [(doc, 0.0) for doc in bm25_docs]

        # 3. Combine Candidates (Deduplicate)
        seen = set()
        candidates = []
        
        # Prioritize vector results for initial order
        for doc, sim in processed_vector_results + bm25_results:
            key = (doc.metadata.get('file_id'), doc.metadata.get('page'), doc.metadata.get('chunk_index'), doc.page_content[:50])
            if key not in seen:
                seen.add(key)
                # Keep the vector similarity if available, else 0.0
                doc.metadata['initial_score'] = sim
                candidates.append(doc)

        # 4. Reranking
        final_results = []
        if self.reranker and candidates:
            pairs = [[question, doc.page_content] for doc in candidates]
            # CrossEncoder returns logits
            scores = self.reranker.predict(pairs)
            
            # Apply Sigmoid to get 0-1 probability
            import numpy as np
            probs = 1 / (1 + np.exp(-scores))
            
            scored_candidates = sorted(zip(candidates, probs), key=lambda x: x[1], reverse=True)
            final_results = scored_candidates
        else:
            # If no reranker, use vector similarity
            # Re-sort by initial_score (which is Cosine Sim for vector results)
            # BM25 results will have 0.0 and be at bottom unless they were also in vector results
            candidates.sort(key=lambda x: x.metadata.get('initial_score', 0.0), reverse=True)
            final_results = [(doc, doc.metadata.get('initial_score', 0.0)) for doc in candidates]

        # 5. Threshold Filtering
        filtered_results = []
        for doc, score in final_results:
            if score >= settings.SCORE_THRESHOLD:
                filtered_results.append((doc, float(score)))
                
        return filtered_results[:top_k]

    def _manual_filter(self, results, filter_dict):
        if not filter_dict:
            return results
        filtered = []
        for doc, score in results:
            if self._check_filter(doc, filter_dict):
                filtered.append((doc, score))
        return filtered

    def _check_filter(self, doc, filter_dict):
        for k, v in filter_dict.items():
            if doc.metadata.get(k) != v:
                return False
        return True

    def clear_storage(self) -> bool:
        try:
            if os.path.exists(self.storage_path):
                shutil.rmtree(self.storage_path)
            self.vectorstore = None
            self.bm25 = None
            self.documents = []
            return True
        except Exception as e:
            print(f"[Retriever] Failed to clear storage: {e}")
            return False

    def file_exists(self, file_id: str) -> bool:
        if self.vectorstore is None:
            return False
        if hasattr(self.vectorstore, 'docstore'):
             for doc in self.vectorstore.docstore._dict.values():
                 if doc.metadata.get("file_id") == file_id:
                     return True
        return False
