from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_openai import OpenAIEmbeddings
from src.config import Config

class VectorStoreManager:
    def __init__(self):
        self.embeddings = OpenAIEmbeddings(api_key=Config.OPENAI_API_KEY)
        self.vector_store = None

    def create_vector_store(self, documents):
        """Splits documents and creates a FAISS vector index."""
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=Config.CHUNK_SIZE,
            chunk_overlap=Config.CHUNK_OVERLAP
        )
        split_docs = text_splitter.split_documents(documents)
        
        self.vector_store = FAISS.from_documents(split_docs, self.embeddings)
        return self.vector_store

    def get_retriever(self):
        if not self.vector_store:
            raise ValueError("Vector store not initialized. Upload documents first.")
        return self.vector_store.as_retriever()