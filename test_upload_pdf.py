"""
Test script to upload PDF to FastAPI
Run: python test_upload_pdf.py
"""

import requests
import json

API_URL = "http://127.0.0.1:8080"

def test_upload_txt():
    """Test with simple txt file first"""
    print("📤 Testing TXT upload...")
    
    # Create test file
    with open("test_doc.txt", "w", encoding="utf-8") as f:
        f.write("This is a test document for debugging. It contains some sample text.")
    
    # Upload
    with open("test_doc.txt", "rb") as f:
        files = {"file": ("test_doc.txt", f, "text/plain")}
        data = {"document_name": "test"}
        
        response = requests.post(
            f"{API_URL}/v1/documents/upload",
            files=files,
            data=data
        )
    
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 200:
        print(f"✅ Success: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")
        return response.json()["document_id"]
    else:
        print(f"❌ Error Response:")
        try:
            error_data = response.json()
            print(json.dumps(error_data, indent=2, ensure_ascii=False))
            
            # Print traceback if available
            if "traceback" in error_data:
                print("\n" + "="*50)
                print("TRACEBACK:")
                print("="*50)
                print(error_data["traceback"])
        except:
            print(response.text)
        return None

def test_list_documents():
    print("\n📋 Listing all documents...")
    response = requests.get(f"{API_URL}/v1/documents/list")
    print(json.dumps(response.json(), indent=2, ensure_ascii=False))

def test_rag_chat(query: str):
    print(f"\n💬 Testing RAG chat with query: '{query}'")
    
    response = requests.post(
        f"{API_URL}/v1/chat/rag",
        json={
            "model": "Qwen/Qwen3-0.6B",
            "messages": [
                {"role": "user", "content": query}
            ],
            "stream": False,
            "temperature": 0.7,
            "max_tokens": 512
        }
    )
    
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        result = response.json()
        print(f"Response: {result['choices'][0]['message']['content']}")
    else:
        print(f"Error: {response.text}")

def test_upload_pdf():
    """Test with PDF file"""
    print("📤 Testing PDF upload...")
    
    try:
        with open("ssi.pdf", "rb") as f:
            files = {"file": ("ssi.pdf", f, "application/pdf")}
            data = {"document_name": "ssi"}
            
            response = requests.post(
                f"{API_URL}/v1/documents/upload",
                files=files,
                data=data
            )
        
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            print(f"✅ Success: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")
            return response.json()["document_id"]
        else:
            print(f"❌ Error Response:")
            try:
                error_data = response.json()
                print(json.dumps(error_data, indent=2, ensure_ascii=False))
                
                if "traceback" in error_data:
                    print("\n" + "="*50)
                    print("TRACEBACK:")
                    print("="*50)
                    print(error_data["traceback"])
            except:
                print(response.text)
            return None
    except FileNotFoundError:
        print("⚠️  ssi.pdf not found, skipping PDF test")
        return None

if __name__ == "__main__":
    try:
        print("\n" + "="*50)
        print("Testing Document Upload")
        print("="*50 + "\n")
        
        # Test with TXT first (simpler)
        doc_id = test_upload_txt()
        
        if doc_id:
            # Test list
            test_list_documents()
            
            # Test RAG chat
            test_rag_chat("What is this document about?")
        
        # Also test PDF if available
        print("\n" + "-"*50 + "\n")
        pdf_doc_id = test_upload_pdf()
        if pdf_doc_id:
            test_rag_chat("SSI là gì?")
        
        print("\n" + "="*50)
        print("Testing complete!")
        print("="*50)
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()