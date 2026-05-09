from langchain.vectorstores import Chroma
from langchain.vectorstores import FAISS
from langchain.embeddings.openai import OpenAIEmbeddings
from langchain.docstore.document import Document
from langchain.text_splitter import RecursiveCharacterTextSplitter
from typing import List, Dict, Any
import os

class RAGService:
    def __init__(self):
        self.embeddings = OpenAIEmbeddings()
        db_type = os.getenv("VECTOR_DB_TYPE", "chromadb")
        if db_type == "chromadb":
            self.vectorstore = Chroma(persist_directory=os.getenv("CHROMA_DB_PATH", "./chroma_db"), embedding_function=self.embeddings)
        elif db_type == "faiss":
            try:
                self.vectorstore = FAISS.load_local(os.getenv("FAISS_INDEX_PATH", "./faiss_index"), self.embeddings)
            except:
                self.vectorstore = FAISS.from_texts([""], self.embeddings)  # empty
        self.text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)

    def add_texts(self, texts: List[str], metadatas: List[Dict[str, Any]] = None):
        if metadatas is None:
            metadatas = [{}] * len(texts)
        chunks = []
        chunk_metadatas = []
        for text, metadata in zip(texts, metadatas):
            splits = self.text_splitter.split_text(text)
            chunks.extend(splits)
            chunk_metadatas.extend([metadata] * len(splits))
        self.vectorstore.add_texts(chunks, chunk_metadatas)
        self.persist()

    def add_documents(self, documents: List[Document]):
        chunks = self.text_splitter.split_documents(documents)
        self.vectorstore.add_documents(chunks)
        self.persist()

    def similarity_search(self, query: str, k: int = 5) -> List[Document]:
        return self.vectorstore.similarity_search(query, k=k)

    def persist(self):
        if hasattr(self.vectorstore, 'persist'):
            self.vectorstore.persist()