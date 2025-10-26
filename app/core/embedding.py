from sentence_transformers import SentenceTransformer
from typing import List, Union
import numpy as np
from app.core.config import settings

class EmbeddingService:
    """
    Singleton service for EmbeddingGemma model
    Loads model once and reuses it across requests
    """
    _instance = None
    _model = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if self._model is None:
            print(f"🔄 Loading embedding model: {settings.EMBEDDING_MODEL}")
            print("⏳ This may take a few minutes on first run...")
            self._model = SentenceTransformer(settings.EMBEDDING_MODEL)
            print("✅ Embedding model loaded successfully!")
    
    def embed_text(self, text: Union[str, List[str]]) -> np.ndarray:
        """
        Generate embeddings for text
        
        Args:
            text: Single text string or list of texts
            
        Returns:
            numpy array of embeddings (768 dimensions)
        """
        if isinstance(text, str):
            text = [text]
        
        # Generate embeddings
        embeddings = self._model.encode(
            text,
            normalize_embeddings=True,  # Normalize for cosine similarity
            show_progress_bar=False
        )
        
        return embeddings
    
    def get_dimension(self) -> int:
        """Get embedding dimension (768 for EmbeddingGemma)"""
        return self._model.get_sentence_embedding_dimension()
    
    @property
    def model(self):
        """Access to underlying model if needed"""
        return self._model

# Global instance
embedding_service = EmbeddingService()