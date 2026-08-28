import os
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
from config import Config

class VectorStore:
    _instance = None
    
    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance
        
    def __init__(self):
        self.persist_directory = Config.CHROMA_PERSIST_DIRECTORY
        # We use a lightweight local embeddings model
        self.embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
        
        self.db = Chroma(
            persist_directory=self.persist_directory,
            embedding_function=self.embeddings,
            collection_name="it_knowledge_base"
        )
        
    def add_texts(self, texts, metadatas=None):
        self.db.add_texts(texts=texts, metadatas=metadatas)
        self.db.persist()
        
    def similarity_search(self, query, k=3):
        return self.db.similarity_search(query, k=k)
        
    def similarity_search_with_score(self, query, k=3):
        return self.db.similarity_search_with_score(query, k=k)
