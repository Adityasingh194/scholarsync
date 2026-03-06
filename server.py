from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

# Import chatbot services
from chatbot import chat_stream, get_all_threads, delete_thread, init_chatbot
from chatbot import memory


# ---------------------------
# Lifespan (startup/shutdown)
# ---------------------------

@asynccontextmanager
async def lifespan(app: FastAPI):

    saver_cm = await init_chatbot()

    print(" AsyncPostgresSaver initialized")

    yield

    await saver_cm.__aexit__(None, None, None)

    print(" Database connection closed")


# ---------------------------
# FastAPI app
# ---------------------------

app = FastAPI(lifespan=lifespan)


# ---------------------------
# CORS
# ---------------------------

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------------------
# Request models
# ---------------------------

class ChatRequest(BaseModel):
    message: str
    thread_id: str


class HistoryRequest(BaseModel):
    thread_id: str


class DeleteThreadRequest(BaseModel):
    thread_id: str


# ---------------------------
# Streaming chat endpoint
# ---------------------------

@app.post("/chat-stream")
async def chat_stream_endpoint(req: ChatRequest):

    async def event_generator():

        async for chunk in chat_stream(
            req.message,
            req.thread_id
        ):
            yield chunk

    return StreamingResponse(
        event_generator(),
        media_type="text/plain",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
        }
    )


# ---------------------------
# Get conversation history
# ---------------------------

@app.post("/history")
async def get_history_endpoint(req: HistoryRequest):

    if memory.chatbot is None:
        return {"history": []}

    state = await memory.chatbot.aget_state({
        "configurable": {
            "thread_id": req.thread_id
        }
    })

    if not state or "messages" not in state.values:
        return {"history": []}

    return {
        "history": [
            {
                "type": msg.type,
                "content": msg.content
            }
            for msg in state.values["messages"]
        ]
    }


# ---------------------------
# Get all threads
# ---------------------------

@app.get("/threads")
async def threads_endpoint():

    threads = await get_all_threads()

    return {
        "threads": threads
    }


# ---------------------------
# Delete thread
# ---------------------------

@app.delete("/thread")
async def delete_thread_endpoint(req: DeleteThreadRequest):

    success = await delete_thread(req.thread_id)

    return {
        "success": success,
        "thread_id": req.thread_id
    }
