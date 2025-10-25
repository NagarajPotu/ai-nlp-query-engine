from sqlalchemy import create_engine, inspect
from rapidfuzz import fuzz, process

class SchemaDiscovery:
    def analyze_database(self, connection_string: str) -> dict:
        """
        Discover tables, columns, and relationships dynamically.
        """
        try:
            engine = create_engine(connection_string)
            inspector = inspect(engine)
            schema = {"tables": []}

            for table_name in inspector.get_table_names():
                columns = inspector.get_columns(table_name)
                schema["tables"].append({
                    "name": table_name,
                    "columns": [{"name": c["name"], "type": str(c["type"])} for c in columns],
                })

            return schema
        except Exception as e:
            return {"error": str(e)}

    def map_natural_language_to_schema(self, query: str, schema: dict) -> dict:
        """
        Simple fuzzy matching between query text and schema column names.
        """
        all_columns = []
        for table in schema.get("tables", []):
            for col in table["columns"]:
                all_columns.append(col["name"])

        matches = process.extract(query, all_columns, scorer=fuzz.WRatio, limit=5)
        return {"mapped_columns": matches}

# ✅ No import from 'backend.schema_discovery' here!  
# This removes the circular import.
