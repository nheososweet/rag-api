from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
import httpx
import json
import time
import uuid
from typing import AsyncGenerator
from app.core.config import settings
from app.schemas.chat import (
    ChatCompletionRequest, 
    ChatCompletionResponse,
    ChatCompletionResponseChoice,
    Message
)

router = APIRouter()

async def stream_from_vllm(request: ChatCompletionRequest) -> AsyncGenerator[str, None]:
    """
    Stream responses directly from vLLM server
    """
    try:
        async with httpx.AsyncClient(timeout=None) as client:
            async with client.stream(
                "POST",
                f"{settings.VLLM_URL}/v1/chat/completions",
                json={
                    "model": request.model,
                    "messages": [msg.dict() for msg in request.messages],
                    "temperature": request.temperature,
                    "max_tokens": request.max_tokens,
                    "stream": True
                },
                headers={"Content-Type": "application/json"}
            ) as response:
                
                if response.status_code != 200:
                    error_text = await response.aread()
                    yield f"data: {json.dumps({'error': error_text.decode()})}\n\n"
                    return
                
                # Read and forward each line from vLLM
                async for line in response.aiter_lines():
                    if not line.strip():
                        continue
                    
                    # Forward the line as-is (it's already in SSE format)
                    if line.startswith("data: "):
                        yield f"{line}\n\n"
                        
                        # Check if this is the [DONE] message
                        if line.strip() == "data: [DONE]":
                            break
                    
    except httpx.RequestError as e:
        yield f"data: {json.dumps({'error': f'vLLM connection error: {str(e)}'})}\n\n"
        yield "data: [DONE]\n\n"
    except Exception as e:
        yield f"data: {json.dumps({'error': f'Streaming error: {str(e)}'})}\n\n"
        yield "data: [DONE]\n\n"

@router.post("/chat/completions")
async def create_chat_completion(request: ChatCompletionRequest):
    """
    Handle chat completion requests with optional streaming support
    """
    try:
        if request.stream:
            # Return streaming response
            return StreamingResponse(
                stream_from_vllm(request),
                media_type="text/event-stream",
                headers={
                    "Cache-Control": "no-cache",
                    "Connection": "keep-alive",
                    "X-Accel-Buffering": "no"  # Disable nginx buffering if behind proxy
                }
            )
        else:
            # Regular non-streaming response
            async with httpx.AsyncClient(timeout=120.0) as client:
                response = await client.post(
                    f"{settings.VLLM_URL}/v1/chat/completions",
                    json={
                        "model": request.model,
                        "messages": [msg.dict() for msg in request.messages],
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

                response_data = response.json()
                
                return ChatCompletionResponse(
                    model=request.model,
                    choices=[
                        ChatCompletionResponseChoice(
                            index=idx,
                            message=Message(
                                role="assistant",
                                content=choice.get("message", {}).get("content", "")
                            ),
                            finish_reason=choice.get("finish_reason")
                        )
                        for idx, choice in enumerate(response_data.get("choices", []))
                    ],
                    usage=response_data.get("usage", {})
                )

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