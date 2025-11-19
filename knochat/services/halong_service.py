# knochat/services/halong_service.py

import onnxruntime
import numpy as np
from transformers import AutoTokenizer
from pathlib import Path

class HalongONNXEmbedder:
    def __init__(self, model_dir="onnx_models/Halong", batch_size=32, max_len=512):
        self.model_dir = Path(model_dir)
        self.batch_size = batch_size
        self.max_len = max_len

        self.tokenizer = AutoTokenizer.from_pretrained(self.model_dir)
        self.session = onnxruntime.InferenceSession(str(self.model_dir / "model.onnx"))

        self.input_name = self.session.get_inputs()[0].name
        self.attention_name = self.session.get_inputs()[1].name
        self.output_name = self.session.get_outputs()[0].name

    def embed(self, texts):
        embeddings = []
        for i in range(0, len(texts), self.batch_size):
            batch_texts = texts[i:i + self.batch_size]
            tokens = self.tokenizer(batch_texts, padding=True, truncation=True, max_length=self.max_len, return_tensors="np")

            ort_inputs = {
                self.input_name: tokens["input_ids"],
                self.attention_name: tokens["attention_mask"]
            }
            ort_outs = self.session.run([self.output_name], ort_inputs)
            emb = ort_outs[0].mean(axis=1)
            embeddings.append(emb)

        return np.vstack(embeddings)
