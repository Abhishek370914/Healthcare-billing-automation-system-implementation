import chromadb
from chromadb.config import Settings as ChromaSettings
from sentence_transformers import SentenceTransformer
from typing import List, Dict, Any
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from config.config import settings
from src.utils.logger import log

class VectorStore:
    def __init__(self):
        Path(settings.chroma_persist_dir).mkdir(parents=True, exist_ok=True)
        
        self.client = chromadb.PersistentClient(
            path=settings.chroma_persist_dir,
            settings=ChromaSettings(anonymized_telemetry=False)
        )
        
        self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
        
        self.denial_collection = self.client.get_or_create_collection("denials")
        self.claim_collection = self.client.get_or_create_collection("claims")
    
    def add_denial_pattern(self, denial_id: str, denial_data: Dict[str, Any]):
        text = f"{denial_data.get('code', '')} {denial_data.get('reason', '')} {denial_data.get('resolution', '')}"
        embedding = self.embedding_model.encode(text).tolist()
        
        self.denial_collection.add(
            ids=[denial_id],
            embeddings=[embedding],
            documents=[text],
            metadatas=[denial_data]
        )
        log.info(f"Added denial pattern: {denial_id}")
    
    def search_similar_denials(self, query: str, top_k: int = 5) -> List[Dict]:
        query_embedding = self.embedding_model.encode(query).tolist()
        results = self.denial_collection.query(query_embeddings=[query_embedding], n_results=top_k)
        
        similar_denials = []
        if results['ids']:
            for i, doc_id in enumerate(results['ids'][0]):
                similar_denials.append({
                    'id': doc_id,
                    'document': results['documents'][0][i],
                    'metadata': results['metadatas'][0][i],
                    'distance': results['distances'][0][i] if 'distances' in results else 0
                })
        
        return similar_denials
    
    def add_claim(self, claim_id: str, claim_data: Dict[str, Any]):
        text = f"{claim_data.get('procedure_codes', '')} {claim_data.get('diagnosis_codes', '')} {claim_data.get('provider', '')}"
        embedding = self.embedding_model.encode(text).tolist()
        
        self.claim_collection.add(
            ids=[claim_id],
            embeddings=[embedding],
            documents=[text],
            metadatas=[claim_data]
        )
