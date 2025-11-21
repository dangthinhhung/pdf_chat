import streamlit as st
import requests
import time

API_BASE = "http://localhost:4444/v1"

st.set_page_config(layout="wide", page_title="KnoChat PDF", page_icon="📄")

# Custom CSS for chat bubbles and metrics
st.markdown("""
<style>
.user-chat {
    background-color: #f0f2f6;
    padding: 10px;
    border-radius: 10px;
    margin-bottom: 10px;
    text-align: right;
}
.bot-chat {
    background-color: #e8f0fe;
    padding: 10px;
    border-radius: 10px;
    margin-bottom: 10px;
}
.metric-card {
    background-color: #f8f9fa;
    padding: 10px;
    border-radius: 5px;
    border-left: 3px solid #4CAF50;
    margin: 5px 0;
}
</style>
""", unsafe_allow_html=True)

st.sidebar.title("📄 KnoChat PDF")

# ========== Sidebar: Upload ==========
st.sidebar.header("1. Upload PDF")
uploaded_file = st.sidebar.file_uploader("Choose a PDF file", type=["pdf"])

if uploaded_file:
    if st.sidebar.button("Upload"):
        files = {"file": (uploaded_file.name, uploaded_file, "application/pdf")}
        with st.sidebar.status("Uploading...") as status:
            try:
                response = requests.post(f"{API_BASE}/upload", files=files)
                if response.ok:
                    data = response.json()
                    status.update(label="Upload Complete!", state="complete", expanded=False)
                    st.sidebar.success(f"✅ Indexed {data['chunks']} chunks in {data['processing_time_sec']}s")
                    st.rerun() # Refresh to show in list
                else:
                    status.update(label="Upload Failed", state="error")
                    st.sidebar.error(response.text)
            except Exception as e:
                st.sidebar.error(f"Connection Error: {e}")

# ========== Sidebar: File Selection ==========
st.sidebar.header("2. Select Context")
try:
    files_res = requests.get(f"{API_BASE}/files")
    files_data = files_res.json().get("files", [])
except:
    files_data = []

options = ["All Files"] + [f"{f['filename']} ({f['file_id'][:8]}...)" for f in files_data]
file_map = {f"{f['filename']} ({f['file_id'][:8]}...)": f['file_id'] for f in files_data}

selected_option = st.sidebar.selectbox("Chat with:", options)
selected_file_id = None
if selected_option != "All Files":
    selected_file_id = file_map[selected_option]

if st.sidebar.button("🗑️ Clear All Data"):
    if requests.post(f"{API_BASE}/clear_all").ok:
        st.sidebar.success("Cleared!")
        time.sleep(1)
        st.rerun()

# ========== Main Chat Interface ==========
st.title("💬 Chat with your PDFs")

if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        
        # Show metrics for assistant messages
        if msg["role"] == "assistant" and "metrics" in msg:
            metrics = msg["metrics"]
            cols = st.columns(3)
            with cols[0]:
                st.metric("⏱️ Total Time", f"{metrics.get('total_time', 0):.2f}s")
            with cols[1]:
                st.metric("🔍 Retrieval", f"{metrics.get('retrieval_time', 0):.2f}s")
            with cols[2]:
                st.metric("🤖 Generation", f"{metrics.get('generation_time', 0):.2f}s")
        
        if "references" in msg and msg["references"]:
            with st.expander(f"📚 References ({len(msg['references'])} chunks)"):
                for ref in msg["references"]:
                    st.markdown(f"**{ref['filename']}** (Page {ref['page']}, Chunk {ref.get('chunk_index', 0)})")
                    st.caption(f"Score: {ref['score']:.4f}")
                    st.text(ref['content'])
                    st.divider()

# Chat Input
if prompt := st.chat_input("Ask a question..."):
    # Add user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Get bot response
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            start_time = time.time()
            payload = {"question": prompt}
            if selected_file_id:
                payload["file_id"] = selected_file_id
            
            try:
                res = requests.post(f"{API_BASE}/chat", json=payload)
                total_time = time.time() - start_time
                
                if res.ok:
                    data = res.json()
                    answer = data["answer"]
                    references = data.get("references", [])
                    generation_time = data.get("generation_time_sec", 0)
                    retrieval_time = total_time - generation_time
                    
                    st.markdown(answer)
                    
                    # Display metrics
                    metrics = {
                        "total_time": total_time,
                        "retrieval_time": retrieval_time,
                        "generation_time": generation_time
                    }
                    
                    cols = st.columns(3)
                    with cols[0]:
                        st.metric("⏱️ Total Time", f"{total_time:.2f}s")
                    with cols[1]:
                        st.metric("🔍 Retrieval", f"{retrieval_time:.2f}s")
                    with cols[2]:
                        st.metric("🤖 Generation", f"{generation_time:.2f}s")
                    
                    if references:
                        with st.expander(f"📚 References ({len(references)} chunks)"):
                            for ref in references:
                                st.markdown(f"**{ref['filename']}** (Page {ref['page']}, Chunk {ref.get('chunk_index', 0)})")
                                st.caption(f"Score: {ref['score']:.4f}")
                                st.text(ref['content'])
                                st.divider()
                    
                    st.session_state.messages.append({
                        "role": "assistant", 
                        "content": answer,
                        "references": references,
                        "metrics": metrics
                    })
                else:
                    st.error(f"Error: {res.text}")
            except Exception as e:
                st.error(f"Connection Error: {e}")