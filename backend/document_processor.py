import pdfplumber
import docx
import os
import re
import numpy as np
from sentence_transformers import SentenceTransformer
import faiss

class DocumentProcessor:
    def __init__(self):
        # SentenceTransformer model
        self.model = SentenceTransformer('all-MiniLM-L6-v2')
        self.index = None
        self.doc_texts = []  # Stores text chunks from all documents

    def process_documents(self, file_paths: list):
        """
        Process multiple documents, extract text, chunk, embed, and build FAISS index.
        """
        texts = []
        for path in file_paths:
            text = self.extract_text(path)
            chunks = self.dynamic_chunking(text)
            texts.extend(chunks)

        self.doc_texts = texts
        embeddings = self.model.encode(texts)
        self.index = faiss.IndexFlatL2(embeddings.shape[1])
        self.index.add(np.array(embeddings))

    def extract_text(self, file_path: str) -> str:
        ext = os.path.splitext(file_path)[1].lower()
        if ext == ".pdf":
            with pdfplumber.open(file_path) as pdf:
                return "\n".join(page.extract_text() or "" for page in pdf.pages)
        elif ext == ".docx":
            doc = docx.Document(file_path)
            return "\n".join(p.text for p in doc.paragraphs)
        else:
            with open(file_path, "r", errors="ignore") as f:
                return f.read()

    def dynamic_chunking(self, text: str, chunk_size: int = 400):
        """
        Break text into smaller chunks for embeddings.
        """
        paragraphs = re.split(r'\n\s*\n', text)
        chunks, current = [], ""
        for p in paragraphs:
            if len(current) + len(p) < chunk_size:
                current += " " + p
            else:
                chunks.append(current.strip())
                current = p
        if current:
            chunks.append(current.strip())
        return chunks
