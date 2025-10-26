# Qwen API Server

FastAPI server để tích hợp với Qwen LLM thông qua vLLM backend.

## Cấu trúc Project

```
├── app/
│   ├── api/
│   │   └── v1/
│   │       └── chat.py       # Router xử lý endpoint /v1/chat/completions
│   ├── core/
│   │   └── config.py        # Cấu hình (VLLM URL, CORS settings, etc.)
│   ├── schemas/
│   │   └── chat.py          # Pydantic Models cho Request/Response
│   └── main.py              # Điểm khởi động ứng dụng
├── .env                     # File cấu hình biến môi trường
├── requirements.txt         # Dependencies
└── run.sh                   # Script tiện ích để chạy server
```

## API Endpoints

### POST /v1/chat/completions

Chat completion endpoint tương thích với OpenAI API format.

**Request Body:**

```json
{
  "model": "Qwen/Qwen3-0.6B",
  "messages": [
    {
      "role": "user",
      "content": "Xin chào!"
    }
  ],
  "temperature": 0.7,
  "max_tokens": 30000,
  "stream": true
}
```

**Response (stream=false):**

```json
{
  "id": "chatcmpl-xxx",
  "object": "chat.completion",
  "created": 1234567890,
  "model": "Qwen/Qwen3-0.6B",
  "choices": [
    {
      "index": 0,
      "message": {
        "role": "assistant",
        "content": "Xin chào! Tôi có thể giúp gì cho bạn?"
      },
      "finish_reason": "stop"
    }
  ],
  "usage": {
    "prompt_tokens": 10,
    "completion_tokens": 100,
    "total_tokens": 110
  }
}
```

**Response (stream=true):**
Server-Sent Events stream với mỗi chunk có format:

```json
{
  "id": "chatcmpl-xxx",
  "object": "chat.completion.chunk",
  "created": 1234567890,
  "model": "Qwen/Qwen3-0.6B",
  "choices": [
    {
      "index": 0,
      "delta": {
        "content": "Xin "
      },
      "finish_reason": null
    }
  ]
}
```

## Yêu cầu

- Python 3.10+
- vLLM server đang chạy (mặc định ở `http://localhost:8000`)
- Virtual environment (venv)

## Cài đặt

1. Clone repository:

```bash
git clone <repository-url>
cd qwen-api
```

2. Tạo và kích hoạt môi trường ảo:

```bash
# Windows
python -m venv venv
.\venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

3. Cài đặt dependencies:

```bash
pip install -r requirements.txt
```

4. Cấu hình biến môi trường trong file `.env`:

```env
VLLM_URL=http://localhost:8000
API_PORT=8080
ALLOWED_ORIGINS=["*"]
```

## Chạy Server

1. Đảm bảo vLLM server đã được khởi động và đang chạy

2. Khởi động API server:

```bash
# Windows
uvicorn app.main:app --host 0.0.0.0 --port 8080 --reload

# Linux/Mac
./run.sh
```

3. Truy cập Swagger documentation tại: `http://localhost:8080/docs`

## Dependencies

Cập nhật `requirements.txt` với các phiên bản cố định cho các package chính:

```
fastapi==0.119.1
uvicorn==0.38.0
python-dotenv==1.1.1
pydantic==2.12.3
pydantic-settings==2.11.0
httpx==0.28.1
python-multipart==0.0.20
typing-extensions==4.15.0
```

## Môi trường Development

- IDE: Visual Studio Code
- Extensions: Python, Pylance
- Python version: 3.10+
- Package manager: pip

## Lưu ý

1. API được thiết kế để tương thích với OpenAI API format
2. Hỗ trợ cả streaming và non-streaming responses
3. CORS được cấu hình mặc định cho tất cả origins
4. Error handling cho các trường hợp thông thường
5. Logging cho debugging và monitoring

## Troubleshooting

1. **Lỗi kết nối vLLM:**

   - Kiểm tra vLLM server đang chạy
   - Verify URL trong `.env` file
   - Kiểm tra firewall settings

2. **Lỗi CORS:**

   - Cập nhật `ALLOWED_ORIGINS` trong `.env`
   - Kiểm tra headers trong request

3. **Streaming không hoạt động:**
   - Verify client hỗ trợ SSE
   - Kiểm tra `stream=true` trong request
   - Kiểm tra network timeout settings
