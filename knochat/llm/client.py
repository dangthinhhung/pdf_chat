from abc import ABC, abstractmethod
import requests
import os
from typing import Optional
from configs.settings import settings

class LLMClient(ABC):
    @abstractmethod
    def generate(self, prompt: str) -> str:
        pass

class OllamaClient(LLMClient):
    def __init__(self, model_name: str = None, api_url: str = "http://localhost:11434/api/generate"):
        self.model_name = model_name or settings.LLM_MODEL_NAME
        self.api_url = api_url

    def is_model_ready(self) -> bool:
        try:
            resp = requests.get("http://localhost:11434/api/tags")
            tags = resp.json().get("models", [])
            return any(model.get("name") == self.model_name for model in tags)
        except:
            return False

    def generate(self, prompt: str) -> str:
        if not self.is_model_ready():
             pass 
        
        payload = {
            "model": self.model_name,
            "prompt": prompt,
            "stream": False
        }

        try:
            response = requests.post(self.api_url, json=payload)
            response.raise_for_status()
            return response.json().get("response", "").strip()
        except Exception as e:
            print(f"[OllamaClient] Error: {e}")
            return f"Error generating response: {e}"

class LlamaCppClient(LLMClient):
    def __init__(self, model_path: str = None):
        self.model_path = model_path or settings.LLM_MODEL_PATH
        if not os.path.exists(self.model_path):
            raise FileNotFoundError(f"Model file not found at {self.model_path}")
            
        try:
            from llama_cpp import Llama
            self.llm = Llama(
                model_path=self.model_path,
                n_ctx=2048,
                n_threads=8,
                verbose=False
            )
        except ImportError:
            raise ImportError("llama-cpp-python is not installed. Please install it to use LlamaCppClient.")

    def generate(self, prompt: str) -> str:
        output = self.llm(
            prompt,
            max_tokens=512,
            stop=["[End]", "User:", "\n\n"],
            echo=False
        )
        return output['choices'][0]['text'].strip()

class HuggingFaceClient(LLMClient):
    def __init__(self, model_name: str = None):
        self.model_name = model_name or settings.LLM_MODEL_NAME
        pass

    def generate(self, prompt: str) -> str:
        return "HuggingFaceClient not implemented yet."

def get_llm_client(type: str = "llamacpp") -> LLMClient:
    if type == "ollama":
        return OllamaClient()
    elif type == "hf":
        return HuggingFaceClient()
    elif type == "llamacpp":
        return LlamaCppClient()
    else:
        raise ValueError(f"Unknown LLM client type: {type}")
