# 🤖 AI NLP Query Engine

A FastAPI + Streamlit project to query both databases and documents using natural language or SQL.  
Supports PDF, DOCX, TXT document uploads and semantic search with embeddings (FAISS).

---

## Features

1. **Database Connection**
   - Connect to PostgreSQL, MySQL, SQLite, etc.
   - Auto-discover schema and show tables/columns.
   
2. **Document Upload**
   - Upload PDF, DOCX, TXT files.
   - Automatically extract text and create semantic embeddings.
   
3. **NLP Query Interface**
   - Query database using natural language or SQL.
   - Semantic search for documents.
   - Query history and cache support.
   
4. **Results Display**
   - SQL: Table view with row count.
   - Documents: Snippets with relevance.
   - Performance metrics: Response time & cache hits.

---

## Tech Stack

- **Backend:** Python, FastAPI, SQLAlchemy, FAISS, SentenceTransformers  
- **Frontend:** Streamlit  
- **Database:** Any SQL database supported by SQLAlchemy  
- **Document Parsing:** pdfplumber, python-docx  

---

## Installation

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd nlp_query_engine

## Create a virtual environment and activate it:

python -m venv menv
# Windows
.\menv\Scripts\activate
# macOS/Linux
source menv/bin/activate

## Install dependencies:
pip install -r requirements.txt

## 1. Start Backend (FastAPI)
uvicorn main:app --reload --host 127.0.0.1 --port 8000

 ## 2. Start Frontend (Streamlit)
 streamlit run app.py

 ## 3. Open in Browser
 Frontend URL: http://localhost:8501

  ## API Endpoints

/api/connect-database : Connect to your SQL database

/api/upload-documents : Upload and process documents

/api/query : Run SQL or NLP queries

/api/schema : Get current database schema

/api/query/history : Get query history
