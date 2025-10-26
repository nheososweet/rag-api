"""
Test script to verify EmbeddingGemma model works
Run: python test_embedding.py
"""

import sys
import os

# Add app to path
sys.path.insert(0, os.path.dirname(__file__))

from app.core.embedding import embedding_service
from app.services.vector_store import vector_store

def test_embedding():
    print("\n" + "="*50)
    print("🧪 Testing EmbeddingGemma Model")
    print("="*50 + "\n")
    
    # Test 1: Single text
    print("📝 Test 1: Embedding single text")
    text = "Xin chào, tôi là trợ lý AI"
    embedding = embedding_service.embed_text(text)
    print(f"✅ Text: {text}")
    print(f"✅ Embedding shape: {embedding.shape}")
    print(f"✅ Embedding dimension: {embedding_service.get_dimension()}")
    print(f"✅ First 5 values: {embedding[0][:5]}\n")
    
    # Test 2: Multiple texts
    print("📝 Test 2: Embedding multiple texts")
    texts = [
        "Python là ngôn ngữ lập trình",
        "Machine Learning rất thú vị",
        "FastAPI giúp xây dựng API nhanh"
    ]
    embeddings = embedding_service.embed_text(texts)
    print(f"✅ Number of texts: {len(texts)}")
    print(f"✅ Embeddings shape: {embeddings.shape}")
    print("✅ All texts embedded successfully!\n")
    
    # Test 3: Vector Store
    print("📝 Test 3: Testing ChromaDB Vector Store")
    
    # Add test documents
    test_docs = [
        "FastAPI là framework Python để xây dựng API",
        "Qwen là mô hình ngôn ngữ lớn của Alibaba",
        "EmbeddingGemma giúp tạo vector embeddings"
    ]
    
    test_metadata = [
        {"document_id": "test_doc_1", "source": "test", "index": 0},
        {"document_id": "test_doc_1", "source": "test", "index": 1},
        {"document_id": "test_doc_1", "source": "test", "index": 2}
    ]
    
    print(f"📤 Adding {len(test_docs)} test documents...")
    chunk_ids = vector_store.add_documents(
        texts=test_docs,
        metadatas=test_metadata,
        document_id="test_doc_1"
    )
    print(f"✅ Added chunks: {chunk_ids}\n")
    
    # Test search
    print("🔍 Testing search functionality")
    query = "FastAPI là gì?"
    results = vector_store.search(query, top_k=2)
    
    print(f"Query: {query}")
    print(f"Found {results['total_results']} results:\n")
    
    for i, result in enumerate(results['results'], 1):
        print(f"Result {i}:")
        print(f"  Content: {result['content']}")
        print(f"  Score: {result['score']:.4f}")
        print(f"  Chunk ID: {result['chunk_id']}\n")
    
    # Cleanup test data
    print("🧹 Cleaning up test data...")
    vector_store.delete_document("test_doc_1")
    print("✅ Test data cleaned up!")
    
    print("\n" + "="*50)
    print("✅ ALL TESTS PASSED!")
    print("="*50 + "\n")

if __name__ == "__main__":
    try:
        test_embedding()
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()