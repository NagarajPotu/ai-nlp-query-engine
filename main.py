import sys
import os
import time
from typing import List
from fastapi import FastAPI, UploadFile, File, Form

# --- Ensure backend is in path ---
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# --- Import backend modules ---
from backend.schema_discovery import SchemaDiscovery
from backend.query_engine import QueryEngine
from backend.document_processor import DocumentProcessor
from backend.utils.cache import QueryCache

# --- Initialize FastAPI ---
app = FastAPI(title="AI NLP Query Engine", version="1.0")

# --- In-memory state ---
ACTIVE_SCHEMA = None
QUERY_ENGINE = None

# ---------------- Database Connection ----------------
@app.post("/api/connect-database")
async def connect_database(connection_string: str = Form(...)):
    global ACTIVE_SCHEMA, QUERY_ENGINE
    try:
        discovery = SchemaDiscovery()
        schema = discovery.analyze_database(connection_string)
        ACTIVE_SCHEMA = schema
        QUERY_ENGINE = QueryEngine(connection_string)
        return {"message": "Database connected", "schema": schema}
    except Exception as e:
        return {"error": str(e)}

# ---------------- Document Upload ----------------
@app.post("/api/upload-documents")
async def upload_documents(files: List[UploadFile] = File(...)):
    if not QUERY_ENGINE:
        return {"error": "Connect database first!"}

    start_time = time.time()
    processor = DocumentProcessor()
    file_paths = []

    # Ensure upload folder exists
    upload_dir = "data/uploads"
    os.makedirs(upload_dir, exist_ok=True)

    # Save uploaded files
    for f in files:
        dest = os.path.join(upload_dir, f.filename)
        try:
            with open(dest, "wb") as out_file:
                content = await f.read()
                out_file.write(content)
            file_paths.append(dest)
        except Exception as e:
            print(f"Failed to save {f.filename}: {str(e)}")

    # Process documents
    processor.process_documents(file_paths)

    # Update QueryEngine's document processor
    QUERY_ENGINE.doc_processor.doc_texts = processor.doc_texts
    QUERY_ENGINE.doc_processor.index = processor.index

    duration = round(time.time() - start_time, 2)
    return {
        "message": f"{len(file_paths)} file(s) processed",
        "time_taken": f"{duration}s",
        "files": file_paths
    }

# ---------------- Query Endpoint ----------------
@app.post("/api/query")
async def process_query(query: str = Form(...)):
    if not QUERY_ENGINE:
        return {"error": "Database not connected yet"}

    start = time.time()
    try:
        results = QUERY_ENGINE.process_query(query)
    except Exception as e:
        import traceback
        traceback.print_exc()
        return {"error": str(e), "query": query}

    duration = round(time.time() - start, 2)
    return {
        "query": query,
        "results": results.get("results"),  # fixed key
        "performance": {
            "response_time": f"{duration}s",
            "cache_hit": results.get("performance", {}).get("cache_hit", False)
        }
    }

# ---------------- Schema Endpoint ----------------
@app.get("/api/schema")
async def get_schema():
    if not ACTIVE_SCHEMA:
        return {"error": "No active schema"}
    return ACTIVE_SCHEMA

# ---------------- Query History ----------------
@app.get("/api/query/history")
async def get_query_history():
    if not QUERY_ENGINE:
        return {"error": "Engine not initialized"}
    return {"history": QUERY_ENGINE.cache.get_history()}

# ---------------- Root ----------------
@app.get("/")
async def root():
    return {"message": "AI NLP Query Engine is running!"}
