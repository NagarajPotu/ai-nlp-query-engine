# backend/utils/cache.py

class QueryCache:
    def __init__(self):
        self.store = {}      # Stores cached query results
        self.history = []    # Keeps query history

    def get(self, key: str):
        """Return cached result if exists, else None"""
        return self.store.get(key)

    def set(self, key: str, value):
        """Store query result in cache"""
        self.store[key] = value
        self.history.append({"query": key, "result": value})

    def get_history(self):
        """Return full query history"""
        return self.history
