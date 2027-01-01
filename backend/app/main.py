import os
import tempfile
from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse

from app.config import get_settings
from app.schemas import (
    AnalyticsResponse,
    CollectionStatsResponse,
    CollectionsResponse,
    HealthResponse,
    IngestResponse,
    QueryRequest,
    QueryResponse,
    RealtimeAnalyticsResponse,
    SourceChunksResponse,
    SourcesListResponse,
    TextIngestRequest,
    UrlIngestRequest,
)
from app.services.chunker import chunk_text
from app.services.loaders.document_loader import load_document_text
from app.services.loaders.web_loader import load_website
from app.services.loaders.youtube_loader import load_youtube_transcript
from app.services.rag import get_rag_service
from app.services.text_cleaner import clean_text
from app.services.vector_store import get_vector_store, normalize_collection_name

settings = get_settings()

DEMO_PROTECTED_COLLECTIONS = {"dsa-placement-master", "sql"}

app = FastAPI(
    title="KnowledgeFlow API",
    description="KnowledgeFlow - Multi-source knowledge processing API using Supabase pgvector and Groq.",
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_origin_regex=r"https://.*\.vercel\.app|http://localhost:\d+",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def handle_api_prefix(request: Request, call_next):
    """Support deployment behind /api rewrites (such as Vercel multi-service routing) while preserving direct root routes."""
    if request.url.path.startswith("/api/"):
        request.scope["path"] = request.url.path[4:]
    elif request.url.path == "/api":
        request.scope["path"] = "/"
    return await call_next(request)


def validate_collection_name(collection_name: str) -> str:
    normalized = normalize_collection_name(collection_name)

    if not normalized:
        raise HTTPException(status_code=400, detail="Collection name is required.")

    return normalized


def validate_text(text: str) -> None:
    if not text or not text.strip():
        raise HTTPException(status_code=400, detail="No extractable text found in this source.")


def validate_file_size(upload_file: UploadFile) -> None:
    max_bytes = settings.max_file_mb * 1024 * 1024

    upload_file.file.seek(0, os.SEEK_END)
    size = upload_file.file.tell()
    upload_file.file.seek(0)

    if size > max_bytes:
        raise HTTPException(
            status_code=413,
            detail=f"File too large. Max allowed size is {settings.max_file_mb} MB.",
        )


def build_metadatas(
    collection_name: str,
    source_type: str,
    source_name: str,
    source_url: str | None,
    chunks: list,
) -> list[dict]:
    normalized_collection = normalize_collection_name(collection_name)

    return [
        {
            "collection_name": normalized_collection,
            "source_type": source_type,
            "source_name": source_name,
            "source_url": source_url,
            "chunk_index": chunk.index,
        }
        for chunk in chunks
    ]


def ingest_text_to_vector_db(
    collection_name: str,
    source_type: str,
    source_name: str,
    text: str,
    source_url: str | None = None,
    summary: str | None = None,
) -> IngestResponse:
    normalized_collection = validate_collection_name(collection_name)
    validate_text(text)

    cleaned_text = clean_text(text)
    validate_text(cleaned_text)

    original_characters = len(cleaned_text)

    if len(cleaned_text) > settings.max_source_chars:
        cleaned_text = cleaned_text[: settings.max_source_chars]

    chunks = chunk_text(
        cleaned_text,
        max_chunks=settings.max_chunks_per_source,
    )

    if not chunks:
        raise HTTPException(status_code=400, detail="Text was extracted but no chunks were created.")

    metadatas = build_metadatas(
        collection_name=normalized_collection,
        source_type=source_type,
        source_name=source_name,
        source_url=source_url,
        chunks=chunks,
    )

    try:
        vs = get_vector_store()
        added_count = vs.add_chunks(
            normalized_collection,
            [chunk.text for chunk in chunks],
            metadatas,
        )
        if added_count > 0:
            vs.invalidate_collection_cache(normalized_collection)
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Vector store insert failed: {type(exc).__name__}",
        ) from exc

    return IngestResponse(
        collection_name=normalized_collection,
        source_type=source_type,
        source_name=source_name,
        chunks_added=added_count,
        characters=original_characters,
        summary=summary,
    )


@app.get("/", tags=["Root"])
def root() -> dict:
    return {
        "name": "KnowledgeFlow – Multi-source knowledge processing API",
        "status": "running",
        "version": "2.0.0",
        "docs": "/docs",
    }


@app.get("/health", response_model=HealthResponse, tags=["Health"])
def health() -> HealthResponse:
    data = {"status": "ok", "database": "unknown"}

    try:
        get_vector_store().heartbeat()
        data["database"] = "ok"
    except Exception as exc:
        data["status"] = "error"
        data["database"] = f"error: {type(exc).__name__}"

    return HealthResponse(**data)


@app.get("/test-gemini")
def test_gemini():
    settings = get_settings()
    key = (settings.gemini_api_key or "").strip().strip("'\"")
    if not key:
        return {"status": "error", "error": "GEMINI_API_KEY is empty in settings"}
    try:
        from google import genai
        client = genai.Client(api_key=key)
        resp = client.models.generate_content(model="gemini-3.5-flash-lite", contents="Reply with OK")
        return {"status": "ok", "reply": (resp.text or "").strip(), "key_prefix": key[:6] + "..."}
    except Exception as exc:
        return {"status": "error", "error": f"{type(exc).__name__}: {str(exc)}", "key_prefix": key[:6] + "..."}


@app.get("/test-groq")
def test_groq():
    import urllib.request
    import json
    settings = get_settings()
    key = (settings.groq_api_key or "").strip().strip("'\"")
    
    if not key:
        return {"status": "error", "error": "GROQ_API_KEY is empty in settings"}

    req = urllib.request.Request(
        "https://api.groq.com/openai/v1/models",
        headers={"Authorization": f"Bearer {key}", "User-Agent": "KnowledgeFlow/2.0"}
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode())
            return {
                "status": "ok",
                "models_count": len(data.get("data", [])),
                "key_prefix": key[:8] + "...",
                "configured_model": settings.groq_model,
                "commit": "diagnose-groq"
            }
    except Exception as e:
        import traceback
        return {
            "status": "error",
            "error": str(e),
            "key_prefix": key[:8] + "..." if key else "empty",
            "traceback": traceback.format_exc()
        }


@app.get("/analytics", response_model=AnalyticsResponse, tags=["Analytics"])
def get_analytics() -> AnalyticsResponse:
    stats = get_vector_store().get_analytics()
    return AnalyticsResponse(**stats)


@app.get("/analytics/realtime", response_model=RealtimeAnalyticsResponse, tags=["Analytics"])
def get_realtime_analytics_endpoint() -> dict:
    return get_vector_store().get_realtime_analytics()


@app.get("/collections", response_model=CollectionsResponse, tags=["Collections"])
def list_collections() -> CollectionsResponse:
    collections = get_vector_store().list_collections()
    return CollectionsResponse(collections=collections)


@app.get(
    "/collections/{collection_name}/stats",
    response_model=CollectionStatsResponse,
    tags=["Collections"],
)
def get_collection_stats(collection_name: str) -> dict:
    return get_vector_store().collection_stats(collection_name)


@app.get(
    "/collections/{collection_name}/sources",
    response_model=SourcesListResponse,
    tags=["Collections"],
)
def list_collection_sources(collection_name: str) -> SourcesListResponse:
    normalized = validate_collection_name(collection_name)
    sources = get_vector_store().list_sources(normalized)
    return SourcesListResponse(collection_name=normalized, sources=sources)


@app.get(
    "/collections/{collection_name}/sources/{source_name}/chunks",
    response_model=SourceChunksResponse,
    tags=["Collections"],
)
def get_source_chunks(collection_name: str, source_name: str) -> SourceChunksResponse:
    normalized = validate_collection_name(collection_name)
    chunks = get_vector_store().get_source_chunks(normalized, source_name)
    return SourceChunksResponse(
        collection_name=normalized,
        source_name=source_name,
        total_chunks=len(chunks),
        chunks=chunks,
    )


@app.delete("/collections/{collection_name}/sources/{source_name:path}", tags=["Collections"])
def delete_source(collection_name: str, source_name: str) -> dict:
    normalized = validate_collection_name(collection_name)
    vs = get_vector_store()
    vs.delete_source(normalized, source_name)
    vs.invalidate_collection_cache(normalized)
    return {
        "deleted": True,
        "collection_name": normalized,
        "source_name": source_name,
    }


@app.patch("/collections/{collection_name}/rename", tags=["Collections"])
def rename_collection(collection_name: str, payload: dict) -> dict:
    old_col = validate_collection_name(collection_name)
    if old_col in DEMO_PROTECTED_COLLECTIONS:
        raise HTTPException(status_code=403, detail=f"Demo collection '{old_col}' is protected and cannot be renamed.")
    new_col = validate_collection_name(str(payload.get("new_name", "")))
    vs = get_vector_store()
    renamed = vs.rename_collection(old_col, new_col)
    vs.invalidate_collection_cache(old_col)
    return {"renamed": True, "old_name": old_col, "new_name": renamed}


@app.delete("/collections/{collection_name}", tags=["Collections"])
def delete_collection(collection_name: str) -> dict:
    normalized_collection = validate_collection_name(collection_name)
    if normalized_collection in DEMO_PROTECTED_COLLECTIONS:
        raise HTTPException(status_code=403, detail=f"Demo collection '{normalized_collection}' is protected from public deletion.")
    vs = get_vector_store()
    vs.delete_collection(normalized_collection)
    vs.invalidate_collection_cache(normalized_collection)

    return {
        "deleted": True,
        "collection_name": normalized_collection,
    }


@app.post("/ingest/text", response_model=IngestResponse, tags=["Ingestion"])
def ingest_text(payload: TextIngestRequest) -> IngestResponse:
    return ingest_text_to_vector_db(
        collection_name=payload.collection_name,
        source_type="text",
        source_name=payload.source_name or "pasted_text",
        text=payload.text,
    )


@app.post("/ingest/file", response_model=IngestResponse, tags=["Ingestion"])
def ingest_file(
    collection_name: str = Form(...),
    source_name: str | None = Form(None),
    file: UploadFile = File(...),
) -> IngestResponse:
    validate_collection_name(collection_name)
    validate_file_size(file)

    original_filename = file.filename or "uploaded_file"
    safe_source_name = source_name.strip() if source_name and source_name.strip() else original_filename
    suffix = Path(original_filename).suffix.lower()

    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as temp:
            temp.write(file.file.read())
            temp_path = temp.name

        text = load_document_text(temp_path, original_filename)

        return ingest_text_to_vector_db(
            collection_name=collection_name,
            source_type="file",
            source_name=safe_source_name,
            text=text,
        )

    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Could not ingest file: {type(exc).__name__}") from exc
    finally:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)


@app.post("/ingest/url", response_model=IngestResponse, tags=["Ingestion"])
def ingest_url(payload: UrlIngestRequest) -> IngestResponse:
    try:
        text = load_website(payload.url)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Could not load website: {type(exc).__name__}") from exc

    return ingest_text_to_vector_db(
        collection_name=payload.collection_name,
        source_type="url",
        source_name=payload.url,
        text=text,
        source_url=payload.url,
    )


@app.post("/ingest/youtube", response_model=IngestResponse, tags=["Ingestion"])
def ingest_youtube(payload: UrlIngestRequest) -> IngestResponse:
    try:
        data = load_youtube_transcript(payload.url)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return ingest_text_to_vector_db(
        collection_name=payload.collection_name,
        source_type="youtube",
        source_name=data["source_name"],
        text=data["text"],
        source_url=data["source_url"],
        summary=data.get("summary"),
    )


@app.post("/query/stream", tags=["Query"])
def query_stream(payload: QueryRequest):
    if not payload.question.strip():
        raise HTTPException(status_code=400, detail="Question is required.")

    rag_service = get_rag_service()
    active_mode = payload.mode if payload.mode and payload.mode != "standard" else (payload.persona or "standard")

    return StreamingResponse(
        rag_service.answer_stream(
            collection_name=payload.collection_name,
            question=payload.question,
            top_k=payload.top_k,
            persona=active_mode,
            chat_history=payload.chat_history,
            source_names=payload.source_names,
        ),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


@app.post("/query", response_model=QueryResponse, tags=["Query"])
def query(payload: QueryRequest) -> dict:
    if not payload.question.strip():
        raise HTTPException(status_code=400, detail="Question is required.")

    try:
        active_mode = payload.mode if payload.mode and payload.mode != "standard" else (payload.persona or "standard")
        result = get_rag_service().answer(
            collection_name=payload.collection_name,
            question=payload.question,
            top_k=payload.top_k,
            persona=active_mode,
            chat_history=payload.chat_history,
            source_names=payload.source_names,
        )

        sources = []

        for item in result.get("sources", []):
            metadata = item.get("metadata", {}) or {}

            sources.append(
                {
                    "source_type": metadata.get("source_type", "unknown"),
                    "source_name": metadata.get("source_name", "unknown"),
                    "chunk_index": metadata.get("chunk_index"),
                    "text": item.get("text", ""),
                    "score": item.get("score"),
                    "metadata": metadata,
                }
            )

        return {
            "answer": result.get("answer", ""),
            "sources": sources,
        }
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Query failed: {type(exc).__name__}")