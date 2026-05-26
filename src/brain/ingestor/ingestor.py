import json
import os
from abc import ABC, abstractmethod
from typing import List, Dict, Any

class BaseIngestor(ABC):
    """Abstract base class for all knowledge ingestion sources."""
    
    @abstractmethod
    def fetch_data(self) -> List[Dict[str, Any]]:
        """Retrieve data from the source and return a list of memory objects."""
        pass

class Mem0ApiIngestor(BaseIngestor):
    """Ingestor for the Mem0 Cloud API."""
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = 'https://api.mem0.ai/v1'

    def fetch_data(self) -> List[Dict[str, Any]]:
        import requests
        print(f'[Mem0ApiIngestor] Connecting to Mem0 API...')
        headers = {'Authorization': f'Bearer {self.api_key}', 'Content-Type': 'application/json'}
        try:
            response = requests.get(f'{self.base_url}/memories', headers=headers)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f'[Mem0ApiIngestor] Error: {e}')
            return []

class LocalFileIngestor(BaseIngestor):
    """Ingestor for local JSON/CSV exports."""
    def __init__(self, file_path: str):
        self.file_path = file_path

    def fetch_data(self) -> List[Dict[str, Any]]:
        print(f'[LocalFileIngestor] Reading from {self.file_path}...')
        try:
            with open(self.file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f'[LocalFileIngestor] Error: {e}')
            return []

class KnowledgeEngine:
    """Orchestrates the ingestion of knowledge into the digital brain."""
    def __init__(self, storage_path: str):
        self.storage_path = storage_path
        os.makedirs(storage_path, exist_ok=True)

    def process(self, ingestor: BaseIngestor):
        data = ingestor.fetch_data()
        if not data:
            print('[KnowledgeEngine] No data retrieved. Skipping save.')
            return

        filename = f"{type(ingestor).__name__.lower()}.json"
        full_path = os.path.join(self.storage_path, filename)
        
        with open(full_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4)
        
        print(f'[KnowledgeEngine] Successfully ingested {len(data)} records to {full_path}')
        return data
