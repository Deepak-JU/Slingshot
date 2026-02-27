import os
import chromadb
from chromadb.utils import embedding_functions
from dotenv import load_dotenv
import logging

load_dotenv()

logger = logging.getLogger("thanatos.rag")

CHROMA_PATH = os.getenv("CHROMA_DB_PATH", "./data/chroma_db")

class RAGEngine:
    def __init__(self):
        self.client = chromadb.PersistentClient(path=CHROMA_PATH)

        self.embedding_function = embedding_functions.DefaultEmbeddingFunction()

        self.collection = self.client.get_or_create_collection(
            name="threat_intel",
            embedding_function=self.embedding_function
        )

    def query_threat_intel(self, query_text: str):
        try:
            results = self.collection.query(
                query_texts=[query_text],
                n_results=3
            )
            documents = results.get("documents", [[]])[0]
            return "\n".join(documents) if documents else ""
        except Exception as e:
            logger.error(f"RAG query failed: {e}")
            return ""