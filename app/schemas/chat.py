from typing import List, Optional, Literal, Union
from pydantic import BaseModel, Field, field_validator
from time import time
import uuid

SUPPORTED_MODELS = ["Qwen/Qwen3-0.6B"]

class Message(BaseModel):
    role: str
    content: str

class ChatCompletionRequest(BaseModel):
    model: str = Field(description="Model name. Currently supports: Qwen/Qwen3-0.6B")
    messages: List[Message]
    temperature: Optional[float] = Field(default=0.7, ge=0.0, le=2.0)
    max_tokens: Optional[int] = Field(default=1024, ge=1)
    stream: Optional[bool] = False

    @field_validator("model")
    def validate_model(cls, v):
        if v not in SUPPORTED_MODELS:
            raise ValueError(f"Model must be one of {SUPPORTED_MODELS}")
        return v

class DeltaMessage(BaseModel):
    role: Optional[str] = None
    content: Optional[str] = None

class ChatCompletionResponseChoice(BaseModel):
    index: int
    message: Message
    finish_reason: Optional[str] = None

class ChatCompletionStreamResponseChoice(BaseModel):
    index: int
    delta: DeltaMessage
    finish_reason: Optional[str] = None

class ChatCompletionResponse(BaseModel):
    id: str = Field(default_factory=lambda: f"chatcmpl-{uuid.uuid4()}")
    object: str = "chat.completion"
    created: int = Field(default_factory=lambda: int(time()))
    model: str
    choices: List[ChatCompletionResponseChoice]
    usage: dict

class ChatCompletionStreamResponse(BaseModel):
    id: str = Field(default_factory=lambda: f"chatcmpl-{uuid.uuid4()}")
    object: str = "chat.completion.chunk"
    created: int = Field(default_factory=lambda: int(time()))
    model: str
    choices: List[ChatCompletionStreamResponseChoice]