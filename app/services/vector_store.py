import chromadb
from chromadb.config import Settings as ChromaSettings
from typing import List, Dict, Optional
import uuid
from datetime import datetime
from app.core.config import settings
from app.core.embedding import embedding_service

class VectorStore:
    """
    Singleton service for ChromaDB vector store
    """
    _instance = None
    _client = None
    _collection = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if self._client is None:
            print(f"🔄 Initializing ChromaDB at: {settings.VECTOR_STORE_PATH}")
            
            # Initialize ChromaDB client
            self._client = chromadb.PersistentClient(
                path=settings.VECTOR_STORE_PATH,
                settings=ChromaSettings(
                    anonymized_telemetry=False
                )
            )
            
            # Get or create collection
            self._collection = self._client.get_or_create_collection(
                name="documents",
                metadata={"description": "Document embeddings for RAG"}
            )
            
            print(f"✅ ChromaDB initialized! Current documents: {self._collection.count()}")
    
    def add_documents(
        self, 
        texts: List[str], 
        metadatas: List[Dict],
        document_id: str
    ) -> List[str]:
        """
        Add document chunks to vector store
        
        Args:
            texts: List of text chunks
            metadatas: List of metadata dicts for each chunk
            document_id: ID of the parent document
            
        Returns:
            List of chunk IDs
        """
        # Generate embeddings
        embeddings = embedding_service.embed_text(texts)
        
        # Generate unique IDs for each chunk
        chunk_ids = [f"{document_id}_chunk_{i}" for i in range(len(texts))]
        
        # Add to ChromaDB
        self._collection.add(
            embeddings=embeddings.tolist(),
            documents=texts,
            metadatas=metadatas,
            ids=chunk_ids
        )
        
        return chunk_ids
    
    def search(
        self, 
        query: str, 
        top_k: int = None,
        filter_metadata: Optional[Dict] = None
    ) -> Dict:
        """
        Search for similar documents
        
        Args:
            query: Search query text
            top_k: Number of results to return
            filter_metadata: Optional metadata filter
            
        Returns:
            Dictionary with results
        """
        if top_k is None:
            top_k = settings.TOP_K_RETRIEVAL
        
        # Generate query embedding
        query_embedding = embedding_service.embed_text(query)[0]
        
        # Search in ChromaDB
        results = self._collection.query(
            query_embeddings=[query_embedding.tolist()],
            n_results=top_k,
            where=filter_metadata
        )
        
        # Format results
        formatted_results = []
        if results['ids'] and len(results['ids'][0]) > 0:
            for i in range(len(results['ids'][0])):
                formatted_results.append({
                    'chunk_id': results['ids'][0][i],
                    'content': results['documents'][0][i],
                    'score': float(1 - results['distances'][0][i]),  # Convert distance to similarity
                    'metadata': results['metadatas'][0][i]
                })
        
        return {
            'query': query,
            'results': formatted_results,
            'total_results': len(formatted_results)
        }
    
    def delete_document(self, document_id: str) -> bool:
        """
        Delete all chunks of a document
        
        Args:
            document_id: ID of document to delete
            
        Returns:
            True if deleted successfully
        """
        try:
            # Get all chunk IDs for this document
            results = self._collection.get(
                where={"document_id": document_id}
            )
            
            if results['ids']:
                self._collection.delete(ids=results['ids'])
                return True
            return False
        except Exception as e:
            print(f"Error deleting document: {e}")
            return False
    
    def list_documents(self) -> List[Dict]:
        """
        List all unique documents in the store
        
        Returns:
            List of document metadata
        """
        try:
            # Get all items
            results = self._collection.get()
            
            # Extract unique documents
            docs_dict = {}
            if results['metadatas']:
                for metadata in results['metadatas']:
                    doc_id = metadata.get('document_id')
                    if doc_id and doc_id not in docs_dict:
                        docs_dict[doc_id] = metadata
            
            return list(docs_dict.values())
        except Exception as e:
            print(f"Error listing documents: {e}")
            return []
    
    def count(self) -> int:
        """Get total number of chunks in store"""
        return self._collection.count()
    
    def clear(self):
        """Clear all documents from store (use with caution!)"""
        self._client.delete_collection("documents")
        self._collection = self._client.create_collection(
            name="documents",
            metadata={"description": "Document embeddings for RAG"}
        )

# Global instance
vector_store = VectorStore()