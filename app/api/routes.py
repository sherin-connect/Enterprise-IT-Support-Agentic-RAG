from pathlib import Path

from fastapi import APIRouter, UploadFile, File, HTTPException, Header
from pydantic import BaseModel, Field

from app.core.config import get_settings
from app.rag.workflow import app
from app.rag.state import AgentState
from app.rag.vectorstore import add_documents
from app.services.ingestion import (
    load_documents,
    chunk_documents,
    supported_docs,
)


# ============================================================
# ROUTER
# ============================================================

router = APIRouter(prefix="/api")

settings = get_settings()


# ============================================================
# REQUEST MODEL
# ============================================================

class ChatRequest(BaseModel):
    question: str = Field(
        min_length=2,
        max_length=3000
    )


# ============================================================
# HEALTH CHECK
# ============================================================

@router.get("/health")
def health():

    return {
        "status": "ok",
        "service": settings.app_name
    }


# ============================================================
# CHAT ENDPOINT
# ============================================================

@router.post("/chat")
def chat(payload: ChatRequest):

    try:

        initial_state: AgentState = {
            "question": payload.question,
            "current_query": payload.question,

            "kb_docs": [],

            "web_results": "",

            "kb_grade": "",
            "web_grade": "",

            "answer": "",

            "source_used": "",

            "retry_count": 0,

            "trace": []
        }

        result = app.invoke(initial_state)

        return {
            "answer": result["answer"],

            "source_used": result["source_used"],

            "trace": result.get("trace", []),

            "current_query": result.get(
                "current_query",
                payload.question
            )
        }

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        ) from e


# ============================================================
# INGEST DOCUMENT ENDPOINT
# ============================================================

@router.post("/ingest")
async def ingest(
    file: UploadFile = File(...),
    x_admin_key: str = Header(default="")
):

    # --------------------------------------------------------
    # ADMIN AUTHENTICATION
    # --------------------------------------------------------

    if x_admin_key != settings.admin_api_key:

        raise HTTPException(
            status_code=401,
            detail="Invalid admin key"
        )


    # --------------------------------------------------------
    # CHECK FILE EXTENSION
    # --------------------------------------------------------

    file_name = file.filename or ""

    suffix = Path(file_name).suffix.lower().replace(".", "")


    if suffix not in supported_docs:

        raise HTTPException(
            status_code=400,
            detail=(
                f"Supported file types: "
                f"{', '.join(supported_docs)}"
            )
        )


    # --------------------------------------------------------
    # SAVE UPLOADED FILE
    # --------------------------------------------------------

    upload_dir = Path(settings.upload_dir)

    upload_dir.mkdir(
        parents=True,
        exist_ok=True
    )


    destination = upload_dir / Path(file_name).name


    destination.write_bytes(
        await file.read()
    )


    # --------------------------------------------------------
    # LOAD DOCUMENT
    # --------------------------------------------------------

    docs = load_documents(destination)


    # --------------------------------------------------------
    # CREATE CHUNKS
    # --------------------------------------------------------

    chunks = chunk_documents(docs)


    # --------------------------------------------------------
    # ADD TO PINECONE
    # --------------------------------------------------------

    ids = add_documents(chunks)


    return {

        "message": "Document indexed successfully",

        "file": destination.name,

        "chunks": len(chunks),

        "ids_created": len(ids)
    }
