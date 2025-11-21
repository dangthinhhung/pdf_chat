import json
import os
from pathlib import Path
from typing import List, Dict, Optional
from configs.settings import settings

class FileRegistry:
    def __init__(self):
        self.registry_path = settings.STORAGE_DIR / "files.json"
        self._ensure_registry()

    def _ensure_registry(self):
        if not self.registry_path.exists():
            self._save_registry({})

    def _load_registry(self) -> Dict:
        try:
            with open(self.registry_path, "r") as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            return {}

    def _save_registry(self, data: Dict):
        with open(self.registry_path, "w") as f:
            json.dump(data, f, indent=2)

    def add_file(self, file_id: str, filename: str, metadata: Dict = None):
        registry = self._load_registry()
        registry[file_id] = {
            "file_id": file_id,
            "filename": filename,
            "uploaded_at": metadata.get("uploaded_at"),
            "chunks": metadata.get("chunks", 0)
        }
        self._save_registry(registry)

    def list_files(self) -> List[Dict]:
        registry = self._load_registry()
        return list(registry.values())

    def get_file(self, file_id: str) -> Optional[Dict]:
        registry = self._load_registry()
        return registry.get(file_id)

    def clear(self):
        self._save_registry({})
