from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from rag import RAG  
from generate import generate_answer  # Your local LLM generator

# === Init FastAPI ===
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for dev, restrict in prod
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# === Models ===
class Question(BaseModel):
    question: str

# === Init RAG instance ===
rag = RAG(db_path="./chroma_db")  # Ensure this is your persistent ChromaDB path

# === API Endpoint ===
@app.post("/api/ask")
async def ask_question(q: Question):
    user_question = q.question.strip()
    print(f"📩 Received: {user_question}")

    # Step 1: Retrieve relevant context from ChromaDB
    retrieved_chunks = rag.query_all(user_question, top_k=4)

    # Join the 'text' fields from the retrieved chunks into context string
    context = "\n\n".join(chunk["text"] for chunk in retrieved_chunks) if retrieved_chunks else ""

    if not context:
        print("⚠️ No context found.")
        return {"answer": "لم أتمكن من العثور على سياق للإجابة على هذا السؤال."}

    # Step 2: Generate answer using your LLM with context
    answer = generate_answer(user_question, context=context)
    return {"answer": answer}
