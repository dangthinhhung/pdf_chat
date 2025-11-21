import numpy as np
from transformers import AutoTokenizer, AutoModel
import torch
from typing import List
from langchain_core.embeddings import Embeddings
from configs.settings import settings

class HalongEmbedder:
    def __init__(self, model_name: str = None, batch_size: int = 32, max_len: int = 512):
        # Use HF model ID from settings or default
        self.model_name = model_name or "hiieu/halong_embedding"
        self.batch_size = batch_size
        self.max_len = max_len

        print(f"[HalongEmbedder] Loading model: {self.model_name}")
        self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
        self.model = AutoModel.from_pretrained(self.model_name)
        self.model.eval() # Set to eval mode

    def embed(self, texts: List[str]) -> np.ndarray:
        embeddings = []
        with torch.no_grad():
            for i in range(0, len(texts), self.batch_size):
                batch_texts = texts[i:i + self.batch_size]
                inputs = self.tokenizer(batch_texts, padding=True, truncation=True, max_length=self.max_len, return_tensors="pt")
                
                outputs = self.model(**inputs)
                # Mean pooling
                attention_mask = inputs['attention_mask']
                token_embeddings = outputs.last_hidden_state
                input_mask_expanded = attention_mask.unsqueeze(-1).expand(token_embeddings.size()).float()
                sum_embeddings = torch.sum(token_embeddings * input_mask_expanded, 1)
                sum_mask = torch.clamp(input_mask_expanded.sum(1), min=1e-9)
                emb = sum_embeddings / sum_mask
                
                # Normalize embeddings
                emb = torch.nn.functional.normalize(emb, p=2, dim=1)
                
                embeddings.append(emb.numpy())

        return np.vstack(embeddings) if embeddings else np.array([])

class LangchainHalongEmbedder(Embeddings):
    def __init__(self, embedder: HalongEmbedder):
        self.embedder = embedder

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        return self.embedder.embed(texts).tolist()

    def embed_query(self, text: str) -> List[float]:
        return self.embedder.embed([text])[0].tolist()
