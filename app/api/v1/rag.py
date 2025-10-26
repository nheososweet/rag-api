# from fastapi import APIRouter, HTTPException
# from fastapi.responses import StreamingResponse
# import httpx
# import json
# from typing import AsyncGenerator, List

# from app.core.config import settings
# from app.schemas.chat import ChatCompletionRequest, Message
# from app.services.vector_store import vector_store

# router = APIRouter()

# def build_rag_prompt(query: str, context_chunks: List[dict]) -> str:
#     """
#     Build prompt with retrieved context for RAG
    
#     Args:
#         query: User's question
#         context_chunks: Retrieved relevant document chunks
        
#     Returns:
#         Formatted prompt with context
#     """
#     if not context_chunks:
#         return query
    
#     # Build context section
#     context_text = "\n\n".join([
#         f"[Document {i+1}]: {chunk['content']}"
#         for i, chunk in enumerate(context_chunks)
#     ])
    
#     # Build RAG prompt
#     rag_prompt = f"""Dựa trên các tài liệu sau, hãy trả lời câu hỏi của người dùng. Nếu thông tin trong tài liệu không đủ để trả lời, hãy nói rõ điều đó.

# TÀI LIỆU THAM KHẢO:
# {context_text}

# CÂU HỎI: {query}

# TRẢ LỜI:"""
    
#     return rag_prompt

# async def stream_from_vllm_with_rag(
#     request: ChatCompletionRequest,
#     context_chunks: List[dict]
# ) -> AsyncGenerator[str, None]:
#     """
#     Stream responses from vLLM with RAG context
#     """
#     try:
#         # Get the last user message
#         last_message = request.messages[-1]
        
#         # Build RAG prompt
#         rag_prompt = build_rag_prompt(last_message.content, context_chunks)
        
#         # Replace last message with RAG-enhanced prompt
#         messages = request.messages[:-1] + [
#             Message(role="user", content=rag_prompt)
#         ]
        
#         async with httpx.AsyncClient(timeout=None) as client:
#             async with client.stream(
#                 "POST",
#                 f"{settings.VLLM_URL}/v1/chat/completions",
#                 json={
#                     "model": request.model,
#                     "messages": [msg.dict() for msg in messages],
#                     "temperature": request.temperature,
#                     "max_tokens": request.max_tokens,
#                     "stream": True
#                 },
#                 headers={"Content-Type": "application/json"}
#             ) as response:
                
#                 if response.status_code != 200:
#                     error_text = await response.aread()
#                     yield f"data: {json.dumps({'error': error_text.decode()})}\n\n"
#                     return
                
#                 async for line in response.aiter_lines():
#                     if not line.strip():
#                         continue
                    
#                     if line.startswith("data: "):
#                         yield f"{line}\n\n"
                        
#                         if line.strip() == "data: [DONE]":
#                             break
                    
#     except httpx.RequestError as e:
#         yield f"data: {json.dumps({'error': f'vLLM connection error: {str(e)}'})}\n\n"
#         yield "data: [DONE]\n\n"
#     except Exception as e:
#         yield f"data: {json.dumps({'error': f'Streaming error: {str(e)}'})}\n\n"
#         yield "data: [DONE]\n\n"

# @router.post("/chat/rag")
# async def chat_with_rag(request: ChatCompletionRequest):
#     """
#     Chat completion with RAG (Retrieval-Augmented Generation)
    
#     Flow:
#     1. Extract user's last message
#     2. Search vector store for relevant documents
#     3. Build RAG prompt with context
#     4. Send to vLLM for generation
#     5. Stream response back
#     """
#     try:
#         # Get last user message for retrieval
#         last_message = request.messages[-1]
#         print(f"Last message: {last_message}")
        
#         if last_message.role != "user":
#             raise HTTPException(
#                 status_code=400,
#                 detail="Last message must be from user"
#             )
        
#         # Search for relevant documents
#         search_results = vector_store.search(
#             query=last_message.content,
#             top_k=settings.TOP_K_RETRIEVAL
#         )
        
#         context_chunks = search_results['results']
        
#         # Add context info to response headers
#         context_info = {
#             "X-RAG-Chunks-Found": str(len(context_chunks)),
#             "X-RAG-Search-Query": last_message.content
#         }
        
#         if request.stream:
#             # Stream response with RAG
#             return StreamingResponse(
#                 stream_from_vllm_with_rag(request, context_chunks),
#                 media_type="text/event-stream",
#                 headers={
#                     **context_info,
#                     "Cache-Control": "no-cache",
#                     "Connection": "keep-alive",
#                     "X-Accel-Buffering": "no"
#                 }
#             )
#         else:
#             # Non-streaming RAG response
#             rag_prompt = build_rag_prompt(last_message.content, context_chunks)
            
#             messages = request.messages[:-1] + [
#                 Message(role="user", content=rag_prompt)
#             ]
            
#             async with httpx.AsyncClient(timeout=120.0) as client:
#                 response = await client.post(
#                     f"{settings.VLLM_URL}/v1/chat/completions",
#                     json={
#                         "model": request.model,
#                         "messages": [msg.dict() for msg in messages],
#                         "temperature": request.temperature,
#                         "max_tokens": request.max_tokens,
#                         "stream": False
#                     },
#                     headers={"Content-Type": "application/json"}
#                 )

#                 if response.status_code != 200:
#                     raise HTTPException(
#                         status_code=response.status_code,
#                         detail=f"vLLM error: {response.text}"
#                     )

#                 return response.json()

#     except HTTPException:
#         raise
#     except httpx.RequestError as e:
#         raise HTTPException(
#             status_code=503,
#             detail=f"Cannot connect to vLLM server: {str(e)}"
#         )
#     except Exception as e:
#         raise HTTPException(
#             status_code=500,
#             detail=f"Internal error: {str(e)}"
#         )

# @router.post("/chat/rag/debug")
# async def debug_rag(request: ChatCompletionRequest):
#     """
#     Debug endpoint to see what context will be retrieved
#     without actually calling vLLM
#     """
#     try:
#         last_message = request.messages[-1]
        
#         # Search for relevant documents
#         search_results = vector_store.search(
#             query=last_message.content,
#             top_k=settings.TOP_K_RETRIEVAL
#         )
        
#         context_chunks = search_results['results']
#         rag_prompt = build_rag_prompt(last_message.content, context_chunks)
        
#         return {
#             "query": last_message.content,
#             "retrieved_chunks": len(context_chunks),
#             "context_details": context_chunks,
#             "final_prompt": rag_prompt
#         }
        
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
import httpx
import json
from typing import AsyncGenerator, List

from app.core.config import settings
from app.schemas.chat import ChatCompletionRequest, Message
from app.services.vector_store import vector_store

router = APIRouter()

def build_rag_prompt(query: str, context_chunks: List[dict]) -> str:
    """
    Build prompt with retrieved context for RAG
    
    Args:
        query: User's question
        context_chunks: Retrieved relevant document chunks
        
    Returns:
        Formatted prompt with context
    """
    if not context_chunks:
        return query
    
    # Build context section
    context_text = "\n\n".join([
        f"[Document {i+1}]: {chunk['content']}"
        for i, chunk in enumerate(context_chunks)
    ])
    
    # Build RAG prompt
    rag_prompt = f"""
            Bạn là một chuyên gia phân tích tài chính có kinh nghiệm, đồng thời là trợ lý thông minh.

            NHIỆM VỤ CỦA BẠN:
            - Ưu tiên sử dụng thông tin trong phần **TÀI LIỆU THAM KHẢO** để trả lời.
            - Nếu tài liệu có **nhiều số liệu hoặc thông tin mâu thuẫn**, hãy **nêu rõ nguồn hoặc ngữ cảnh của từng số liệu** (ví dụ: “theo kế hoạch ĐHCĐ”, “theo ước tính SSI Research”).
            - Không được tự suy luận ngoài tài liệu. Nếu thông tin không rõ ràng hoặc thiếu, hãy nêu rõ điều đó.
            - Nếu câu hỏi không liên quan đến tài liệu (ví dụ: chào hỏi, kiến thức chung, hoặc hỏi ngoài chủ đề), hãy **trả lời tự nhiên như một trợ lý AI thông minh** mà không cần nhắc tới “tài liệu không có thông tin”.

            TÀI LIỆU THAM KHẢO:
            {context_text}

            CÂU HỎI: {query}

            TRẢ LỜI:
            """
    
    return rag_prompt

async def stream_from_vllm_with_rag(
    request: ChatCompletionRequest,
    context_chunks: List[dict]
) -> AsyncGenerator[str, None]:
    """
    Stream responses from vLLM with RAG context
    """
    try:
        # Get the last user message
        last_message = request.messages[-1]
        
        # Build RAG prompt
        rag_prompt = build_rag_prompt(last_message.content, context_chunks)
        
        # Ensure prompt is proper UTF-8 string
        if isinstance(rag_prompt, bytes):
            rag_prompt = rag_prompt.decode('utf-8')
        
        # Replace last message with RAG-enhanced prompt
        messages = request.messages[:-1] + [
            Message(role="user", content=rag_prompt)
        ]
        
        # Convert messages to dict
        messages_dict = [msg.dict() for msg in messages]
        
        # Prepare request payload
        payload = {
            "model": request.model,
            "messages": messages_dict,
            "temperature": request.temperature,
            "max_tokens": request.max_tokens,
            "stream": True
        }
        
        print(f"📤 Sending RAG request to vLLM...")
        print(f"   Chunks used: {len(context_chunks)}")
        print(f"   Prompt length: {len(rag_prompt)} chars")
        
        # FIRST: Send RAG metadata as a special SSE event
        metadata = {
            "type": "rag_metadata",
            "chunks_found": len(context_chunks),
            "query": last_message.content,
            "model": request.model
        }
        yield f"data: {json.dumps(metadata, ensure_ascii=False)}\n\n"
        
        async with httpx.AsyncClient(timeout=None) as client:
            async with client.stream(
                "POST",
                f"{settings.VLLM_URL}/v1/chat/completions",
                json=payload,
                headers={"Accept": "text/event-stream"}
            ) as response:
                
                print(f"📥 vLLM response status: {response.status_code}")
                
                if response.status_code != 200:
                    error_text = await response.aread()
                    try:
                        error_msg = error_text.decode('utf-8', errors='replace')
                    except:
                        error_msg = str(error_text)
                    
                    print(f"❌ vLLM error: {error_msg}")
                    yield f"data: {json.dumps({'error': error_msg}, ensure_ascii=False)}\n\n"
                    return
                
                # Forward stream from vLLM
                async for line in response.aiter_lines():
                    if not line.strip():
                        continue
                    
                    if line.startswith("data: "):
                        yield f"{line}\n\n"
                        
                        if line.strip() == "data: [DONE]":
                            break
                    
    except httpx.RequestError as e:
        error_msg = f'vLLM connection error: {str(e)}'
        print(f"❌ {error_msg}")
        yield f"data: {json.dumps({'error': error_msg}, ensure_ascii=False)}\n\n"
        yield "data: [DONE]\n\n"
    except Exception as e:
        error_msg = f'Streaming error: {str(e)}'
        print(f"❌ {error_msg}")
        import traceback
        traceback.print_exc()
        yield f"data: {json.dumps({'error': error_msg}, ensure_ascii=False)}\n\n"
        yield "data: [DONE]\n\n"

@router.post("/chat/rag")
async def chat_with_rag(request: ChatCompletionRequest):
    """
    Chat completion with RAG (Retrieval-Augmented Generation)
    
    Flow:
    1. Extract user's last message
    2. Search vector store for relevant documents
    3. Build RAG prompt with context
    4. Send to vLLM for generation
    5. Stream response back
    """
    try:
        # Get last user message for retrieval
        last_message = request.messages[-1]
        
        if last_message.role != "user":
            raise HTTPException(
                status_code=400,
                detail="Last message must be from user"
            )
        
        # Search for relevant documents
        search_results = vector_store.search(
            query=last_message.content,
            top_k=settings.TOP_K_RETRIEVAL
        )
        
        context_chunks = search_results['results']
        
        # Add context info to response headers
        context_info = {
            "X-RAG-Chunks-Found": str(len(context_chunks)),
            "X-RAG-Search-Query": last_message.content
        }
        
        if request.stream:
            # Stream response with RAG
            return StreamingResponse(
                stream_from_vllm_with_rag(request, context_chunks),
                media_type="text/event-stream; charset=utf-8",  # FIX: Add charset
                headers={
                    # Remove Vietnamese characters from headers
                    "X-RAG-Chunks-Found": str(len(context_chunks)),
                    # Don't put Vietnamese text in headers - causes latin-1 error
                    # "X-RAG-Search-Query": last_message.content,  # REMOVE THIS
                    "Cache-Control": "no-cache",
                    "Connection": "keep-alive",
                    "X-Accel-Buffering": "no"
                }
            )
        else:
            # Non-streaming RAG response
            rag_prompt = build_rag_prompt(last_message.content, context_chunks)
            
            messages = request.messages[:-1] + [
                Message(role="user", content=rag_prompt)
            ]
            
            print(f"📤 Sending non-streaming request to vLLM...")
            
            async with httpx.AsyncClient(timeout=120.0) as client:
                response = await client.post(
                    f"{settings.VLLM_URL}/v1/chat/completions",
                    json={
                        "model": request.model,
                        "messages": [msg.dict() for msg in messages],
                        "temperature": request.temperature,
                        "max_tokens": request.max_tokens,
                        "stream": False
                    },
                    headers={"Content-Type": "application/json"}
                )

                if response.status_code != 200:
                    raise HTTPException(
                        status_code=response.status_code,
                        detail=f"vLLM error: {response.text}"
                    )

                result = response.json()
                
                # Add RAG metadata to response
                if "metadata" not in result:
                    result["metadata"] = {}
                result["metadata"]["rag_chunks_used"] = len(context_chunks)
                
                return result

    except HTTPException:
        raise
    except httpx.RequestError as e:
        raise HTTPException(
            status_code=503,
            detail=f"Cannot connect to vLLM server: {str(e)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Internal error: {str(e)}"
        )

@router.post("/chat/rag/debug")
async def debug_rag(request: ChatCompletionRequest):
    """
    Debug endpoint to see what context will be retrieved
    without actually calling vLLM
    """
    try:
        last_message = request.messages[-1]
        
        # Search for relevant documents
        search_results = vector_store.search(
            query=last_message.content,
            top_k=settings.TOP_K_RETRIEVAL
        )
        
        context_chunks = search_results['results']
        rag_prompt = build_rag_prompt(last_message.content, context_chunks)
        
        return {
            "query": last_message.content,
            "retrieved_chunks": len(context_chunks),
            "context_details": context_chunks,
            "final_prompt": rag_prompt
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")