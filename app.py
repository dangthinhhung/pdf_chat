import streamlit as st
import requests

API_BASE = "http://localhost:4444/v1"

st.set_page_config(layout="wide")
st.sidebar.title("📄 PDF Chat")

# ========== Upload ==========
uploaded_file = st.sidebar.file_uploader("Upload a PDF", type=["pdf"])

if uploaded_file:
    files = {"file": (uploaded_file.name, uploaded_file, "application/pdf")}
    with st.spinner("📤 Uploading and processing..."):
        response = requests.post(f"{API_BASE}/upload", files=files)

    if response.ok:
        json_data = response.json()
        st.sidebar.success(
            f"✅ Uploaded: {json_data['chunks']} chunks in {json_data.get('processing_time_sec', '?')}s"
        )
        st.session_state["last_file_id"] = json_data["file_id"]
    else:
        st.sidebar.error("❌ Upload failed")

if st.sidebar.button("🗑️ Clear All Storage"):
    res = requests.post(f"{API_BASE}/clear_all")
    if res.ok:
        st.sidebar.success("✅ Cleared!")
    else:
        st.sidebar.error("❌ Failed to clear")

# ========== Tabs ==========
tab1, tab2 = st.tabs(["💬 Ask", "🔍 Query"])

# ========== Tab 1: Ask (LLM + References) ==========
with tab1:
    st.title("💬 Ask your PDF with LLM")
    question = st.text_input("Ask a question:")
    if st.button("🔎 Submit (LLM)") and question:
        with st.spinner("Thinking..."):
            res = requests.post(f"{API_BASE}/ask", json={"question": question})
        if res.ok:
            data = res.json()
            st.session_state["answer"] = data["answer"]
            st.session_state["references"] = data.get("references", [])
            st.session_state["generation_time"] = data.get("generation_time_sec", "?")
        else:
            st.error("❌ Failed to get answer")

    col1, col2 = st.columns([2, 1])
    with col1:
        st.markdown("### 💡 Answer")
        st.write(st.session_state.get("answer", "📝 Ask something..."))
        gen_time = st.session_state.get("generation_time")
        if gen_time:
            st.caption(f"🕒 Generated in {gen_time} seconds")

    with col2:
        st.markdown("### 📚 References")
        refs = st.session_state.get("references", [])
        if refs:
            for ref in refs:
                file_id = ref["file_id"]
                page = ref["page"]
                filename = ref["filename"]
                score = ref["score"]

                st.markdown(f"""
                **Filename**: {filename}  
                **Page**: {page}  
                **Score**: {score}
                """)
                pdf_url = f"http://localhost:8080/storage/pages/{file_id}/page-{page}.pdf"
                st.components.v1.iframe(pdf_url, height=400)
        else:
            st.info("No references to show yet.")

# ========== Tab 2: Query (Raw chunks) ==========
with tab2:
    st.title("🔍 Search Raw Chunks")
    query = st.text_input("Enter query:")
    if st.button("📄 Submit (Query)") and query:
        with st.spinner("Searching..."):
            res = requests.post(f"{API_BASE}/query", json={"question": query})
        if res.ok:
            chunks = res.json()
            st.session_state["query_results"] = chunks
        else:
            st.error("❌ Failed to query documents")

    results = st.session_state.get("query_results", [])
    if results:
        for i, ref in enumerate(results):
            file_id = ref["file_id"]
            page = ref["page"]
            filename = ref["filename"]
            score = ref["score"]
            content = ref["content"]

            st.markdown(f"### 📄 Result {i + 1}")
            st.markdown(f"""
            - **Filename**: {filename}  
            - **Page**: {page}  
            - **Score**: {score}  
            - **Content**:  

text
            {content}

            """)
            pdf_url = f"http://localhost:8080/storage/pages/{file_id}/page-{page}.pdf"
            st.components.v1.iframe(pdf_url, height=400)
    else:
        st.info("No results yet.")