import streamlit as st
import requests
import pandas as pd
import time

BASE_URL = "http://127.0.0.1:8000/api"

st.set_page_config(page_title="AI NLP Query Engine", layout="wide")
st.title("🤖 AI NLP Query Engine")

# ---------------- Database Connection ----------------
st.header("1️⃣ Database Connection")
conn_str = st.text_input("Enter your database connection string:")

if st.button("Test Connection"):
    progress = st.progress(0)
    try:
        for i in range(0, 101, 20):
            progress.progress(i)
            time.sleep(0.1)  # simulate connection progress
        res = requests.post(f"{BASE_URL}/connect-database", data={"connection_string": conn_str})
        res_json = res.json()
        progress.empty()

        if "error" in res_json:
            st.error(res_json["error"])
        else:
            st.success("✅ Connected successfully!")
            schema = res_json.get("schema")
            if schema:
                st.write("**Discovered Schema:**")
                st.json(schema)
            else:
                st.info("No schema information returned.")
    except Exception as e:
        progress.empty()
        st.error(f"❌ Connection failed: {e}")

# ---------------- Document Upload ----------------
st.header("2️⃣ Upload Documents")
uploaded_files = st.file_uploader(
    "Upload PDF, DOCX, or TXT files",
    type=["pdf", "docx", "txt"],
    accept_multiple_files=True
)

if st.button("Upload & Process Documents"):
    if not uploaded_files:
        st.warning("Please upload at least one document before processing.")
    else:
        progress = st.progress(0)
        try:
            files_data = [('files', (f.name, f.getvalue())) for f in uploaded_files]
            for i in range(0, 101, 20):
                progress.progress(i)
                time.sleep(0.05)
            res = requests.post(f"{BASE_URL}/upload-documents", files=files_data)
            res_json = res.json()
            progress.empty()

            if "error" in res_json:
                st.error(res_json["error"])
            else:
                st.success(res_json.get("message", "✅ Documents processed successfully!"))
                st.write("**Processed Files:**")
                st.write(res_json.get("files", []))
        except Exception as e:
            progress.empty()
            st.error(f"❌ Upload failed: {e}")

# ---------------- Query Input ----------------
st.header("3️⃣ Query")
query_text = st.text_input("Enter SQL or Document query:")

if st.button("Run Query"):
    if not query_text.strip():
        st.warning("Please enter a query first.")
    else:
        progress = st.progress(0)
        try:
            for i in range(0, 101, 20):
                progress.progress(i)
                time.sleep(0.05)
            res = requests.post(f"{BASE_URL}/query", data={"query": query_text})
            res_json = res.json()
            progress.empty()

            if "error" in res_json:
                st.error(res_json["error"])
            else:
                results = res_json.get("results")
                perf = res_json.get("performance", {})
                cache_hit = perf.get("cache_hit", False)

                # Show cache hit indicator
                if cache_hit:
                    st.success("⚡ Result retrieved from cache!")
                else:
                    st.info("🆕 Fresh query executed.")

                if not results:
                    st.warning("No results returned from the API.")
                else:
                    st.subheader("📊 Results")

                    # SQL Query Results
                    if results.get("type") == "SQL":
                        rows = results.get("rows", [])
                        if rows:
                            df = pd.DataFrame(rows)
                            st.dataframe(df, use_container_width=True)
                        else:
                            st.info("No rows found for this SQL query.")

                    # Document Query Results
                    elif results.get("type") == "document":
                        matches = results.get("matches", [])
                        if matches:
                            for match in matches:
                                snippet = match.get("snippet", "")
                                st.markdown(f"- **Snippet:** {snippet}")
                        else:
                            st.info("No document matches found.")

                # Show performance info
                st.write("⚙️ **Performance:**", perf)

        except Exception as e:
            progress.empty()
            st.error(f"❌ Query failed: {e}")
