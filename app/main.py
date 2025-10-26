from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import traceback
from app.core.config import settings
from app.api.v1 import chat, documents, rag

app = FastAPI(
    title="Qwen API with RAG",
    description="API for Qwen model with Retrieval-Augmented Generation",
    version="1.0.0"
)

# Add exception handler to show detailed errors
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Catch all exceptions and return detailed error"""
    error_traceback = traceback.format_exc()
    print("\n" + "="*50)
    print("❌ EXCEPTION CAUGHT:")
    print("="*50)
    print(error_traceback)
    print("="*50 + "\n")
    
    return JSONResponse(
        status_code=500,
        content={
            "detail": str(exc),
            "type": type(exc).__name__,
            "traceback": error_traceback
        }
    )

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(chat.router, prefix="/v1", tags=["Chat"])
app.include_router(documents.router, prefix="/v1/documents", tags=["Documents"])
app.include_router(rag.router, prefix="/v1", tags=["RAG"])

@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "ok",
        "message": "Qwen API with RAG is running",
        "endpoints": {
            "chat": "/v1/chat/completions",
            "rag_chat": "/v1/chat/rag",
            "upload_document": "/v1/documents/upload",
            "list_documents": "/v1/documents/list",
            "search_documents": "/v1/documents/search",
            "stats": "/v1/documents/stats"
        }
    }

@app.get("/health")
async def health():
    """Detailed health check"""
    from app.services.vector_store import vector_store
    
    return {
        "status": "healthy",
        "vllm_url": settings.VLLM_URL,
        "embedding_model": settings.EMBEDDING_MODEL,
        "vector_store": {
            "total_documents": len(vector_store.list_documents()),
            "total_chunks": vector_store.count()
        }
    }

if __name__ == "__main__":
    import uvicorn
    # Add log_level="debug" to see more details
    uvicorn.run("app.main:app", host="0.0.0.0", port=settings.API_PORT, reload=True, log_level="debug")