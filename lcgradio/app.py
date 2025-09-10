import os
import gradio as gr
from langchain.chains import RetrievalQA
from langchain_community.vectorstores import Chroma
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import TextLoader, PyPDFLoader

# 🔑 Set your Gemini API key
os.environ["GOOGLE_API_KEY"] = "AIzaSyCjuxxtNrdu-PFbk8bfSoLD89xbwA8gzlQ"

# LLM + embeddings
llm = ChatGoogleGenerativeAI(model="gemini-1.5-flash")
embeddings = GoogleGenerativeAIEmbeddings(model="models/embedding-001")

# helper: build retriever from uploaded doc
def build_retriever(file_path):
    if file_path.endswith(".txt"):
        loader = TextLoader(file_path)
    elif file_path.endswith(".pdf"):
        loader = PyPDFLoader(file_path)
    else:
        raise ValueError("Only .txt or .pdf files supported")

    docs = loader.load()

    # split into chunks
    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    chunks = splitter.split_documents(docs)

    # create vector DB
    vectordb = Chroma.from_documents(chunks, embeddings)
    retriever = vectordb.as_retriever(search_kwargs={"k": 3})
    return retriever

# global retriever (will be set after upload)
retriever = None

# step 1: upload document
def upload_doc(file):
    global retriever
    retriever = build_retriever(file.name)
    return "✅ Document uploaded and processed! Now you can ask questions."

# step 2: ask questions
def rag_chat(query):
    if not retriever:
        return "⚠️ Please upload a document first."
    qa = RetrievalQA.from_chain_type(llm=llm, retriever=retriever, chain_type="stuff")
    return qa.run(query)

# Gradio UI
with gr.Blocks(title="RAG Chatbot") as demo:
    gr.Markdown("## 📚 Upload a Document and Ask Questions (RAG + LangChain + Gradio)")

    with gr.Row():
        file_input = gr.File(label="Upload a TXT or PDF file")
        upload_status = gr.Textbox(label="Upload Status")

    file_input.upload(upload_doc, inputs=file_input, outputs=upload_status)

    inp = gr.Textbox(lines=2, placeholder="Ask a question about your document...")
    out = gr.Textbox(label="Answer")
    btn = gr.Button("Ask")
    btn.click(fn=rag_chat, inputs=inp, outputs=out)

demo.launch()
