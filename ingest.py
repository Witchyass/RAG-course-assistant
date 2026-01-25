# ingest.py  (quick unblock: PyPDFLoader only)
from pathlib import Path
from typing import List
from langchain_community.document_loaders import DirectoryLoader, TextLoader, PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import Chroma

DATA_DIR = Path("data")
PERSIST_DIR = ".chroma"
COLLECTION = "course"

def load_docs() -> List:
    if not DATA_DIR.exists():
        raise FileNotFoundError("Missing 'data/' directory. Add your PDF(s).")
    docs: List = []
    docs.extend(DirectoryLoader(str(DATA_DIR), glob="**/*.pdf",
                                loader_cls=PyPDFLoader, show_progress=True).load())
    try:
        docs.extend(DirectoryLoader(str(DATA_DIR), glob="**/*.md",
                                    loader_cls=TextLoader, show_progress=True).load())
    except: pass
    try:
        docs.extend(DirectoryLoader(str(DATA_DIR), glob="**/*.txt",
                                    loader_cls=TextLoader, show_progress=True).load())
    except: pass
    return docs

def split_docs(docs: List):
    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=180)
    chunks = splitter.split_documents(docs)
    for c in chunks:
        c.metadata["source"] = c.metadata.get("source") or c.metadata.get("file_path") or c.metadata.get("path") or "unknown"
    return chunks

def build_vector_store(chunks: List):
    emb = GoogleGenerativeAIEmbeddings(model="models/text-embedding-004")
    db = Chroma(collection_name=COLLECTION, embedding_function=emb, persist_directory=PERSIST_DIR)
    db.add_documents(chunks); db.persist(); return db

if __name__ == "__main__":
    print("➡️  Loading documents from 'data/' ...")
    docs = load_docs()
    if not docs: raise SystemExit("No documents found.")
    print(f"📄 Loaded {len(docs)} document(s). Splitting ...")
    chunks = split_docs(docs)
    print(f"🔹 Created {len(chunks)} chunks. Building vector store ...")
    build_vector_store(chunks)
    print(f"✅ Ingest complete. Next:  streamlit run app.py")
