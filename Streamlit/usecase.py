# import streamlit as st
# from pathlib import Path
# import time
 
# st.set_page_config(page_title="Chat with PDF", layout="wide")
 
# # --- Sidebar ---
# st.sidebar.markdown(
#     """
#     <div
 
#     </div>
#     """,
#     unsafe_allow_html=True
# )
 
# # Single or multiple uploads
# uploaded_files = st.sidebar.file_uploader(
#     "Upload PDF files",
#     type=["pdf"],
#     accept_multiple_files=True
# )
 
# # --- PDF Processing ---
# st.title("📑 Uploaded PDF Files")
 
# if uploaded_files:
#     # Show progress bar
#     with st.spinner("⏳ Processing uploaded PDFs..."):
#         progress = st.progress(0, text="Starting...")
#         for i in range(100):
#             time.sleep(0.01)  # simulate delay
#             progress.progress(i + 1, text=f"Processing... {i+1}%")
#         progress.empty()
 
#     for pdf in uploaded_files:
#         st.subheader(f"📄 {pdf.name}")
#         st.write(f"**Size:** {round(pdf.size / 1024, 2)} KB")
 
#         # Download button
#         st.download_button(
#             label=f"⬇️ Download {pdf.name}",
#             data=pdf,
#             file_name=pdf.name,
#             mime="application/pdf"
#         )
# else:
#     st.info("No PDF files uploaded yet. Use the sidebar to upload.")
 
# # --- Chat Section ---
# st.title("🤖 Chat with your PDF")
 
# if uploaded_files:
#     # Initialize chat history
#     if "chat_history" not in st.session_state:
#         st.session_state.chat_history = []
 
#     st.subheader("Chat")
 
#     # Display previous chat
#     for role, msg in st.session_state.chat_history:
#         if role == "user":
#             st.markdown(f"**🧑 You:** {msg}")
#         else:
#             st.markdown(f"**🤖 Agent:** {msg}")
 
#     # Input area
#     with st.form(key="chat_form", clear_on_submit=True):
#         user_msg = st.text_input("Ask a question about the PDF:")
#         submit = st.form_submit_button("Send")
 
#     # Simulated chat response
#     if submit and user_msg:
#         st.session_state.chat_history.append(("user", user_msg))
 
#         with st.spinner("🤖 Thinking..."):
#             time.sleep(1.5)  # simulate delay
#             st.session_state.chat_history.append(("agent", "💡 (Agent response will appear here)"))
 
# else:
#     st.info("Please upload at least one PDF to start chatting.")




from llama_index.core import VectorStoreIndex, SimpleDirectoryReader
from llama_index.llms.gemini import Gemini
from llama_index.embeddings.gemini import GeminiEmbedding
from llama_index.core.node_parser import SimpleNodeParser
import tempfile, os
import streamlit as st

# --- Sidebar ---
st.sidebar.markdown(
    """
    <div></div>
    """,
    unsafe_allow_html=True
)

uploaded_files = st.sidebar.file_uploader(
    "Upload PDF files",
    type=["pdf"],
    accept_multiple_files=True
)

# --- PDF Processing + Indexing ---
if uploaded_files:
    # Save PDFs temporarily
    tmp_dir = tempfile.mkdtemp()
    file_paths = []
    for uploaded_file in uploaded_files:
        path = os.path.join(tmp_dir, uploaded_file.name)
        with open(path, "wb") as f:
            f.write(uploaded_file.getvalue())
        file_paths.append(path)

    # Load PDFs into LlamaIndex
    documents = SimpleDirectoryReader(input_files=file_paths).load_data()

    # ✅ Setup Gemini 2.0 Flash LLM + embeddings
    llm = Gemini(model="gemini-2.0-flash")  # Updated LLM
    embed_model = GeminiEmbedding(model="models/embedding-001")  # Embedding model

    # Build index
    parser = SimpleNodeParser()
    nodes = parser.get_nodes_from_documents(documents)

    # Pass Gemini embedding explicitly
    index = VectorStoreIndex(nodes, embed_model=embed_model)
    query_engine = index.as_query_engine(llm=llm)

# --- Chat UI ---
if uploaded_files:
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    st.subheader("Chat")

    for role, msg in st.session_state.chat_history:
        st.markdown(f"**{role}:** {msg}")

    with st.form(key="chat_form", clear_on_submit=True):
        user_msg = st.text_input("Ask a question about the PDF:")
        submit = st.form_submit_button("Send")

    if submit and user_msg:
        st.session_state.chat_history.append(("user", user_msg))
        with st.spinner("🤖 Thinking..."):
            response = query_engine.query(user_msg)  # RAG query
            st.session_state.chat_history.append(("agent", str(response)))
