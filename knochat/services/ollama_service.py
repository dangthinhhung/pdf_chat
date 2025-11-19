#knochat/services/ollama_service.py
import requests
import time

class OllamaService:
    def __init__(self, model_name="hf.co/QuantFactory/Arcee-VyLinh-GGUF:Q4_K_M"):
        self.model_name = model_name
        self.api_url = "http://localhost:11434/api/generate"

    def is_model_ready(self):
        try:
            resp = requests.get("http://localhost:11434/api/tags")
            tags = resp.json().get("models", [])
            return any(model.get("name") == self.model_name for model in tags)
        except:
            return False

    def call_llm(self, prompt: str) -> str:
        print(f"[DEBUG] Model: {self.model_name}")
        print(f"[DEBUG] Prompt (first 300 chars):\n{prompt[:300]}...\n")

        if not self.is_model_ready():
            raise Exception(f"Model '{self.model_name}' is not available on Ollama")

        payload = {
            "model": self.model_name,
            "prompt": prompt,
            "stream": False
        }

        response = requests.post(self.api_url, json=payload)
        response.raise_for_status()

        result = response.json().get("response", "").strip()
        return result