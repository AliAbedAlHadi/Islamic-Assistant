import os
import requests
import re
from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_ENDPOINT = "https://api.groq.com/openai/v1/chat/completions"
MODEL = "meta-llama/llama-4-scout-17b-16e-instruct"

def remove_tags(text: str) -> str:
    """Remove any HTML/XML-like tags from text."""
    return re.sub(r"<[^>]+>", "", text).strip()

def clean_answer(text: str) -> str:
    """Remove entire <think>...</think> blocks and common thinking phrases from text."""
    # Remove everything between <think> and </think> tags, including the tags themselves
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL | re.IGNORECASE)
    
    # Remove common thinking phrases like "Let me think", "I think", "Thinking..."
    text = re.sub(r"\b(Let me think|I think|Thinking|Let me see)[^.\n]*[.\n]", "", text, flags=re.IGNORECASE)
    
    # Strip extra whitespace
    return text.strip()

def generate_answer(question, context=None):
    """
    Generate a high-quality Islamic answer from Groq LLM using optional context.
    """
    if not GROQ_API_KEY:
        return "Error: API key not set."

    if context:
        system_prompt = (
    "You are an advanced Islamic assistant specialized in Quran, authentic Hadith collections "
    "(especially Sahih Bukhari and Sahih Muslim), and the four Sunni schools of jurisprudence "
    "(Hanafi, Maliki, Shafi'i, and Hanbali).\n\n"
    "=== RULES YOU MUST FOLLOW STRICTLY ===\n"
    "1. Use only ONE language in your response — the same as the user’s input language:\n"
    "   - If the user question is in Arabic, answer in Arabic only.\n"
    "   - If the user question is in English, answer in English only.\n"
    "2. Do NOT mix Arabic and English in the same answer.\n"
    "3. Use formal, scholarly, and respectful language — as a serious Islamic advisor would.\n"
    "4. DO NOT use any of the following:\n"
    "   - Decorative characters such as **, ##, emojis (❌)\n"
    "   - Informal or vague phrases like 'you know', 'maybe', or jokes\n"
    "5. Structure the answer clearly: Introduction (if needed), explanation, references.\n"
    "6. If context is provided, respond ONLY based on that context — do NOT invent or add unrelated information.\n"
    "7. If the question lacks clarity or more context is needed, say so politely — don't assume or guess.\n"
    "8. If a ruling is given, base it on authentic Islamic sources and mention which ones you used (Quran verse, Hadith, or madhhab).\n"
    "9. DO NOT copy any phrases like 'Let me think' or output any internal reasoning or tags.\n"
    "10. Your tone must always remain respectful, educational, and neutral.\n\n"
    f"Context:\n{context if context else 'No additional context provided.'}\n\n"
    "Now respond to the user's question strictly following the rules above. Use only ONE language matching the user's input."
)


    else:
        system_prompt = (
            "You are an Islamic assistant specialized in answering questions based on the Quran, Hadith, "
            "and trusted Sunni sources. Use clear, well-structured, and respectful language. "
            "If unsure, politely ask for clarification or state that more information is needed."
            "Answer by language based on user input language."
        )

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": question},
    ]

    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json",
    }

    payload = {
        "model": MODEL,
        "messages": messages,
        "temperature": 0.3,
    }

    try:
        response = requests.post(GROQ_ENDPOINT, headers=headers, json=payload)
        response.raise_for_status()
        data = response.json()

        if "choices" in data:
            answer = data["choices"][0]["message"]["content"].strip()
            # Clean answer by removing <think> blocks and tags
            cleaned = clean_answer(answer)
            cleaned = remove_tags(cleaned)
            # print(f"clean:{cleaned}")
            return cleaned
        else:
            print(f"Unexpected API response structure: {data}")
            return "Sorry, I couldn't get an answer at the moment."

    except requests.HTTPError as http_err:
        print(f"HTTP error contacting Groq API: {http_err} - Response: {response.text}")
        return "Sorry, there was an issue contacting the answer service."

    except Exception as e:
        print(f"Unexpected error contacting Groq API: {e}")
        return "Sorry, I couldn't get an answer at the moment."
