import re
import time
import numpy as np
from difflib import get_close_matches
from sqlalchemy import create_engine, text
from backend.schema_discovery import SchemaDiscovery
from backend.utils.cache import QueryCache
from backend.document_processor import DocumentProcessor

class QueryEngine:
    def __init__(self, connection_string: str):
        self.connection_string = connection_string
        self.engine = create_engine(connection_string)
        self.cache = QueryCache()
        self.doc_processor = DocumentProcessor()
        
        # Discover schema
        self.schema = SchemaDiscovery().analyze_database(connection_string)
        # lowercase table names for case-insensitive matching
        self.table_names = [t["name"].lower() for t in self.schema.get("tables", [])]
        print("[DEBUG] Tables discovered:", self.table_names)

    # --------------------------------------------------------
    # Detect query type: SQL or document
    # --------------------------------------------------------
    def detect_query_type(self, query: str) -> str:
        q = query.lower().strip()
        if re.match(r"^(select|show|insert|update|delete|with)\b", q):
            return "sql"
        sql_keywords = ["students", "employees", "marks", "salary", "table", "count", "list", "rows"]
        return "sql" if any(k in q for k in sql_keywords) else "document"

    # --------------------------------------------------------
    # NLP → SQL (with table name matching)
    # --------------------------------------------------------
    def nlp_to_sql(self, user_query: str):
        q = user_query.lower().strip()
        
        # show/list all TABLE
        match = re.match(r"(show|list) all (\w+)", q)
        if match:
            table_guess = match.group(2)
            # try exact or closest table name
            table_match = get_close_matches(table_guess.lower(), self.table_names, n=1, cutoff=0.6)
            if table_match:
                table_name = table_match[0]
                return f'SELECT * FROM "{table_name}";'
            else:
                return user_query  # fallback
        
        # count students
        if "count" in q and "student" in q:
            table_match = get_close_matches("students", self.table_names, n=1, cutoff=0.6)
            table_name = table_match[0] if table_match else "students"
            return f'SELECT COUNT(*) AS total_students FROM "{table_name}";'
        
        # fallback: assume user typed SQL
        return user_query

    # --------------------------------------------------------
    # Main query processor
    # --------------------------------------------------------
    def process_query(self, user_query: str):
        start = time.time()
        normalized_query = user_query.lower().strip()  # normalize for caching
        cached = self.cache.get(normalized_query)
        if cached:
            return {
                "results": cached,
                "performance": {
                    "response_time": f"{round(time.time() - start, 3)}s",
                    "query_type": self.detect_query_type(user_query),
                    "cache_hit": True
                }
            }
        
        query_type = self.detect_query_type(user_query)
        result_data, error = None, None

        try:
            if query_type == "sql":
                sql_query = self.nlp_to_sql(user_query)
                result_data = self.execute_sql(sql_query)
            else:
                result_data = self.search_documents_semantic(user_query)
        except Exception as e:
            error = str(e)
        
        duration = round(time.time() - start, 3)
        if result_data:
            self.cache.set(normalized_query, result_data)
        
        return {
            "query": user_query,
            "results": result_data if result_data else {"error": error or "No results found."},
            "performance": {
                "response_time": f"{duration}s",
                "query_type": query_type,
                "cache_hit": False
            }
        }

    # --------------------------------------------------------
    # SQL execution
    # --------------------------------------------------------
    def execute_sql(self, query: str):
        with self.engine.connect() as conn:
            result = conn.execute(text(query))
            rows = [dict(row._mapping) for row in result]
            return {"type": "SQL", "query": query, "rows": rows, "count": len(rows)}

    # --------------------------------------------------------
    # Semantic document search (FAISS)
    # --------------------------------------------------------
    def search_documents_semantic(self, query: str, top_k: int = 5):
        if self.doc_processor.index is None or len(self.doc_processor.doc_texts) == 0:
            return self.search_documents_keyword(query)
        
        query_embedding = self.doc_processor.model.encode([query])
        D, I = self.doc_processor.index.search(np.array(query_embedding), top_k)
        
        matches = []
        for idx in I[0]:
            if idx < len(self.doc_processor.doc_texts):
                matches.append({"chunk_index": idx, "snippet": self.doc_processor.doc_texts[idx]})
        
        return {"type": "document", "matches": matches, "count": len(matches)}

    # --------------------------------------------------------
    # Fallback keyword search
    # --------------------------------------------------------
    def search_documents_keyword(self, query: str):
        snippets = []
        q_lower = query.lower()
        for idx, text_chunk in enumerate(self.doc_processor.doc_texts):
            text_content = text_chunk.lower()
            if any(word in text_content for word in q_lower.split()):
                sentences = re.split(r'(?<=[.!?])\s+', text_content)
                for sent in sentences:
                    if any(word in sent for word in q_lower.split()):
                        snippets.append({"chunk_index": idx, "snippet": sent})
        return {"type": "document", "matches": snippets, "count": len(snippets)}
