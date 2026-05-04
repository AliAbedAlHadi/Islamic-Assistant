import os
import json
from tqdm import tqdm
from chromadb import PersistentClient
from sentence_transformers import SentenceTransformer
from jsonpath_ng.ext import parse as jsonpath_parse

# === Configuration ===
DATA_DIR = "./data"
CHROMA_PATH = "./chroma_db"
EMBED_MODEL = "all-MiniLM-L6-v2"

# === Init Chroma + Embedder ===
client = PersistentClient(path=CHROMA_PATH)
embedder = SentenceTransformer(EMBED_MODEL)

# === Helper Functions ===
def embed_text(text):
    return embedder.encode(text, normalize_embeddings=True).tolist()

def get_or_create_collection(name):
    existing = [c.name for c in client.list_collections()]
    return client.get_collection(name=name) if name in existing else client.create_collection(name=name)

def extract_all_text_nodes(data):
    jsonpath_expr = jsonpath_parse('$..*')  # Match all nodes
    matches = jsonpath_expr.find(data)
    texts = []
    for match in matches:
        val = match.value
        if isinstance(val, str) and len(val.strip()) > 10:  # Filter short or empty strings
            texts.append(val.strip())
    return texts

def ingest_json(path, collection_name):
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)

        texts = extract_all_text_nodes(data)
        print(f"🧠 Extracted {len(texts)} chunks from: {path}")

        collection = get_or_create_collection(collection_name)

        for i, text in enumerate(tqdm(texts, desc=f"Ingesting {os.path.basename(path)}")):
            collection.add(
                documents=[text],
                embeddings=[embed_text(text)],
                ids=[f"{os.path.basename(path)}_{i}"],
                metadatas=[{"source": path}]
            )
    except Exception as e:
        print(f"❌ Error reading JSON {path}: {e}")

def recursive_ingest_json(directory):
    for root, _, files in os.walk(directory):
        for file in files:
            if file.lower().endswith(".json"):
                full_path = os.path.join(root, file)
                collection_name = os.path.basename(os.path.dirname(full_path)).lower()
                ingest_json(full_path, collection_name)
    print("✅ Finished ingesting all JSON files.")

# === Main ===
if __name__ == "__main__":
    recursive_ingest_json(DATA_DIR)
