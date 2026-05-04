# rag_system.py
import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
import uuid

# Load embedding model
embedding_model = SentenceTransformer("all-MiniLM-L6-v2")

def embed_text(text: str):
    vector = embedding_model.encode(text, normalize_embeddings=True)
    return vector.tolist()

class RAG:
    def __init__(self, db_path="./chroma_db"):
        self.client = chromadb.PersistentClient(path=db_path)

    def list_collections(self):
        return self.client.list_collections()

    def get_collection(self, name):
        return self.client.get_collection(name=name)

    def query_all(self, question: str, top_k=3):
        query_emb = embed_text(question)
        all_chunks = []

        for col in self.client.list_collections():
            collection = self.client.get_collection(name=col.name)
            result = collection.query(query_embeddings=[query_emb], n_results=top_k)

            for doc, meta in zip(result["documents"][0], result["metadatas"][0]):
                all_chunks.append({
                    "text": doc,
                    "source": meta.get("source", ""),
                    "collection": col.name
                })

        # Optionally sort by relevance later
        return all_chunks

    def add_documents(self, collection_name: str, docs: list[dict]):
        collection = self.get_collection(collection_name) \
            if collection_name in [c.name for c in self.list_collections()] \
            else self.client.create_collection(name=collection_name)

        ids, embeddings, contents, metadatas = [], [], [], []

        for doc in docs:
            text = doc["text"]
            emb = embed_text(text)
            doc_id = doc.get("id") or str(uuid.uuid4())
            metadata = {"source": doc.get("source", "manual")}

            ids.append(doc_id)
            embeddings.append(emb)
            contents.append(text)
            metadatas.append(metadata)

        collection.add(documents=contents, embeddings=embeddings, ids=ids, metadatas=metadatas)
        self.client.persist()
