# from fastapi import APIRouter, UploadFile, File, HTTPException, Form
# from typing import List, Optional
# import uuid
# from datetime import datetime
# import re

# from app.schemas.documents import (
#     DocumentUploadResponse,
#     DocumentListResponse,
#     DocumentDeleteResponse,
#     SearchRequest,
#     SearchResponse,
#     SearchResult
# )
# from app.services.vector_store import vector_store
# from app.core.config import settings

# router = APIRouter()

# def chunk_text(text: str, chunk_size: int = None, overlap: int = None) -> List[str]:
#     """
#     Split text into chunks with overlap
    
#     Args:
#         text: Input text
#         chunk_size: Size of each chunk in characters
#         overlap: Overlap between chunks
        
#     Returns:
#         List of text chunks
#     """
#     if chunk_size is None:
#         chunk_size = settings.CHUNK_SIZE
#     if overlap is None:
#         overlap = settings.CHUNK_OVERLAP
    
#     # Clean text
#     text = re.sub(r'\s+', ' ', text).strip()
    
#     if len(text) <= chunk_size:
#         return [text]
    
#     chunks = []
#     start = 0
    
#     while start < len(text):
#         end = start + chunk_size
        
#         # Try to break at sentence boundary
#         if end < len(text):
#             # Look for sentence endings
#             for punct in ['. ', '! ', '? ', '\n']:
#                 last_punct = text.rfind(punct, start, end)
#                 if last_punct != -1:
#                     end = last_punct + 1
#                     break
        
#         chunk = text[start:end].strip()
#         if chunk:
#             chunks.append(chunk)
        
#         start = end - overlap
    
#     return chunks

# async def process_text_file(file: UploadFile) -> str:
#     """Extract text from uploaded file"""
#     content = await file.read()
    
#     # Handle different encodings
#     for encoding in ['utf-8', 'latin-1', 'cp1252']:
#         try:
#             return content.decode(encoding)
#         except UnicodeDecodeError:
#             continue
    
#     raise HTTPException(status_code=400, detail="Cannot decode file. Unsupported encoding.")

# @router.post("/upload", response_model=DocumentUploadResponse)
# async def upload_document(
#     file: UploadFile = File(...),
#     document_name: Optional[str] = Form(None)
# ):
#     """
#     Upload and process a document for RAG
    
#     Supports: .txt, .md files
#     """
#     try:
#         # Validate file type
#         if not file.filename:
#             raise HTTPException(status_code=400, detail="No filename provided")
        
#         file_ext = file.filename.lower().split('.')[-1]
#         if file_ext not in ['txt', 'md']:
#             raise HTTPException(
#                 status_code=400, 
#                 detail=f"Unsupported file type: {file_ext}. Only .txt and .md files are supported."
#             )
        
#         # Extract text
#         text = await process_text_file(file)
        
#         if not text.strip():
#             raise HTTPException(status_code=400, detail="File is empty")
        
#         # Generate document ID
#         doc_id = str(uuid.uuid4())
#         doc_name = document_name or file.filename
        
#         # Chunk text
#         chunks = chunk_text(text)
        
#         # Prepare metadata for each chunk
#         metadatas = []
#         for i, chunk in enumerate(chunks):
#             metadatas.append({
#                 "document_id": doc_id,
#                 "document_name": doc_name,
#                 "chunk_index": i,
#                 "total_chunks": len(chunks),
#                 "uploaded_at": datetime.now().isoformat(),
#                 "file_type": file_ext
#             })
        
#         # Add to vector store
#         chunk_ids = vector_store.add_documents(
#             texts=chunks,
#             metadatas=metadatas,
#             document_id=doc_id
#         )
        
#         return DocumentUploadResponse(
#             document_id=doc_id,
#             filename=doc_name,
#             chunks_created=len(chunks),
#             message=f"Document uploaded successfully. Created {len(chunks)} chunks."
#         )
        
#     except HTTPException:
#         raise
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=f"Error processing document: {str(e)}")

# @router.get("/list", response_model=DocumentListResponse)
# async def list_documents():
#     """
#     List all documents in vector store
#     """
#     try:
#         documents = vector_store.list_documents()
#         return DocumentListResponse(
#             documents=documents,
#             total=len(documents)
#         )
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=f"Error listing documents: {str(e)}")

# @router.delete("/{document_id}", response_model=DocumentDeleteResponse)
# async def delete_document(document_id: str):
#     """
#     Delete a document and all its chunks from vector store
#     """
#     try:
#         deleted = vector_store.delete_document(document_id)
        
#         if deleted:
#             return DocumentDeleteResponse(
#                 document_id=document_id,
#                 deleted=True,
#                 message="Document deleted successfully"
#             )
#         else:
#             raise HTTPException(
#                 status_code=404,
#                 detail=f"Document with ID {document_id} not found"
#             )
#     except HTTPException:
#         raise
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=f"Error deleting document: {str(e)}")

# @router.post("/search", response_model=SearchResponse)
# async def search_documents(request: SearchRequest):
#     """
#     Search for similar documents
    
#     This is useful for testing the vector store directly
#     """
#     try:
#         results = vector_store.search(
#             query=request.query,
#             top_k=request.top_k
#         )
        
#         # Convert to response format
#         search_results = [
#             SearchResult(**result) for result in results['results']
#         ]
        
#         return SearchResponse(
#             query=request.query,
#             results=search_results,
#             total_results=results['total_results']
#         )
        
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=f"Error searching documents: {str(e)}")

# @router.get("/stats")
# async def get_stats():
#     """
#     Get vector store statistics
#     """
#     try:
#         total_chunks = vector_store.count()
#         documents = vector_store.list_documents()
        
#         return {
#             "total_documents": len(documents),
#             "total_chunks": total_chunks,
#             "embedding_dimension": 768,
#             "model": settings.EMBEDDING_MODEL
#         }
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=f"Error getting stats: {str(e)}")

from fastapi import APIRouter, UploadFile, File, HTTPException, Form
from typing import List, Optional
import uuid
from datetime import datetime
import re
import io
from pypdf import PdfReader

from app.schemas.documents import (
    DocumentUploadResponse,
    DocumentListResponse,
    DocumentDeleteResponse,
    SearchRequest,
    SearchResponse,
    SearchResult
)
from app.services.vector_store import vector_store
from app.core.config import settings

router = APIRouter()

def chunk_text(text: str, chunk_size: int = None, overlap: int = None) -> List[str]:
    """
    Split text into chunks with overlap
    
    Args:
        text: Input text
        chunk_size: Size of each chunk in characters
        overlap: Overlap between chunks
        
    Returns:
        List of text chunks
    """
    if chunk_size is None:
        chunk_size = settings.CHUNK_SIZE
    if overlap is None:
        overlap = settings.CHUNK_OVERLAP
    
    # Clean text
    text = re.sub(r'\s+', ' ', text).strip()
    
    if len(text) <= chunk_size:
        return [text]
    
    chunks = []
    start = 0
    
    while start < len(text):
        end = start + chunk_size
        
        # Try to break at sentence boundary
        if end < len(text):
            # Look for sentence endings
            for punct in ['. ', '! ', '? ', '\n']:
                last_punct = text.rfind(punct, start, end)
                if last_punct != -1:
                    end = last_punct + 1
                    break
        
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        
        start = end - overlap
    
    return chunks

async def process_text_file(file: UploadFile) -> str:
    """Extract text from uploaded file"""
    content = await file.read()
    
    # Handle different encodings
    for encoding in ['utf-8', 'latin-1', 'cp1252']:
        try:
            return content.decode(encoding)
        except UnicodeDecodeError:
            continue
    
    raise HTTPException(status_code=400, detail="Cannot decode file. Unsupported encoding.")

async def process_pdf_file(file: UploadFile) -> str:
    """Extract text from PDF file"""
    try:
        content = await file.read()
        pdf_file = io.BytesIO(content)
        
        # Read PDF
        pdf_reader = PdfReader(pdf_file)
        
        # Extract text from all pages
        text_parts = []
        for page_num, page in enumerate(pdf_reader.pages, 1):
            page_text = page.extract_text()
            if page_text.strip():
                text_parts.append(f"[Page {page_num}]\n{page_text}")
        
        if not text_parts:
            raise HTTPException(status_code=400, detail="No text found in PDF")
        
        return "\n\n".join(text_parts)
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error reading PDF: {str(e)}")

async def process_file(file: UploadFile, file_ext: str) -> str:
    """Route to appropriate file processor based on extension"""
    if file_ext == 'pdf':
        return await process_pdf_file(file)
    else:
        return await process_text_file(file)

@router.post("/upload", response_model=DocumentUploadResponse)
async def upload_document(
    file: UploadFile = File(...),
    document_name: Optional[str] = Form(None)
):
    """
    Upload and process a document for RAG
    
    Supports: .txt, .md, .pdf files
    """
    try:
        import traceback
        # Validate file type
        if not file.filename:
            raise HTTPException(status_code=400, detail="No filename provided")
        
        file_ext = file.filename.lower().split('.')[-1]
        if file_ext not in ['txt', 'md', 'pdf']:
            raise HTTPException(
                status_code=400, 
                detail=f"Unsupported file type: {file_ext}. Supported types: .txt, .md, .pdf"
            )
        
        # Extract text based on file type
        text = await process_file(file, file_ext)
        
        if not text.strip():
            raise HTTPException(status_code=400, detail="File is empty")
        
        # Generate document ID
        doc_id = str(uuid.uuid4())
        doc_name = document_name or file.filename
        
        # Chunk text
        chunks = chunk_text(text)
        
        # Prepare metadata for each chunk
        metadatas = []
        for i, chunk in enumerate(chunks):
            metadatas.append({
                "document_id": doc_id,
                "document_name": doc_name,
                "chunk_index": i,
                "total_chunks": len(chunks),
                "uploaded_at": datetime.now().isoformat(),
                "file_type": file_ext
            })
        
        # Add to vector store
        chunk_ids = vector_store.add_documents(
            texts=chunks,
            metadatas=metadatas,
            document_id=doc_id
        )
        
        return DocumentUploadResponse(
            document_id=doc_id,
            filename=doc_name,
            chunks_created=len(chunks),
            message=f"Document uploaded successfully. Created {len(chunks)} chunks."
        )
        
    except HTTPException:
        raise
    except Exception as e:
        # REPLACE THIS BLOCK
        error_detail = traceback.format_exc()
        print("\n" + "="*50)
        print("❌ ERROR IN UPLOAD:")
        print("="*50)
        print(error_detail)
        print("="*50 + "\n")
        
        raise HTTPException(
            status_code=500, 
            detail={
                "error": str(e),
                "traceback": error_detail
            }
        )

@router.get("/list", response_model=DocumentListResponse)
async def list_documents():
    """
    List all documents in vector store
    """
    try:
        documents = vector_store.list_documents()
        return DocumentListResponse(
            documents=documents,
            total=len(documents)
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error listing documents: {str(e)}")

@router.delete("/{document_id}", response_model=DocumentDeleteResponse)
async def delete_document(document_id: str):
    """
    Delete a document and all its chunks from vector store
    """
    try:
        deleted = vector_store.delete_document(document_id)
        
        if deleted:
            return DocumentDeleteResponse(
                document_id=document_id,
                deleted=True,
                message="Document deleted successfully"
            )
        else:
            raise HTTPException(
                status_code=404,
                detail=f"Document with ID {document_id} not found"
            )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error deleting document: {str(e)}")

@router.post("/search", response_model=SearchResponse)
async def search_documents(request: SearchRequest):
    """
    Search for similar documents
    
    This is useful for testing the vector store directly
    """
    try:
        results = vector_store.search(
            query=request.query,
            top_k=request.top_k
        )
        
        # Convert to response format
        search_results = [
            SearchResult(**result) for result in results['results']
        ]
        
        return SearchResponse(
            query=request.query,
            results=search_results,
            total_results=results['total_results']
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error searching documents: {str(e)}")

@router.get("/stats")
async def get_stats():
    """
    Get vector store statistics
    """
    try:
        total_chunks = vector_store.count()
        documents = vector_store.list_documents()
        
        return {
            "total_documents": len(documents),
            "total_chunks": total_chunks,
            "embedding_dimension": 768,
            "model": settings.EMBEDDING_MODEL
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting stats: {str(e)}")