from typing import List, Optional
from pydantic import BaseModel, Field
from datetime import datetime

class DocumentUploadResponse(BaseModel):
    """Response after uploading a document"""
    document_id: str
    filename: str
    chunks_created: int
    message: str

class DocumentChunk(BaseModel):
    """Represents a chunk of text from a document"""
    chunk_id: str
    document_id: str
    content: str
    metadata: dict

class DocumentListResponse(BaseModel):
    """List of documents in vector store"""
    documents: List[dict]
    total: int

class DocumentDeleteResponse(BaseModel):
    """Response after deleting a document"""
    document_id: str
    deleted: bool
    message: str

class SearchRequest(BaseModel):
    """Request to search documents"""
    query: str = Field(..., description="Search query")
    top_k: Optional[int] = Field(default=3, ge=1, le=10, description="Number of results")

class SearchResult(BaseModel):
    """Single search result"""
    chunk_id: str
    content: str
    score: float
    metadata: dict

class SearchResponse(BaseModel):
    """Response from document search"""
    query: str
    results: List[SearchResult]
    total_results: int