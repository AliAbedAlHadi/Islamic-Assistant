# Islamic Chatbot Project

This project is a comprehensive Islamic Chatbot that utilizes Retrieval-Augmented Generation (RAG) to provide accurate answers based on Islamic knowledge. It features a FastAPI backend and a React-based frontend with integrated speech recognition.

## Project Structure

```
islamic/
├── backend/          # FastAPI server and RAG logic
├── reactislamic/     # React (Vite) frontend application
└── README.md         # Project documentation
```

## Features

- **Islamic Knowledge Base**: Uses RAG to retrieve relevant context from a curated database.
- **Speech Recognition**: Integrated browser-based speech-to-text for easy questioning.
- **Multilingual Support**: Supports both Arabic and English interactions.
- **Local LLM Integration**: Uses a local generator for processing and answering queries.
- **Responsive UI**: Modern chat interface built with React.

---

## Backend (`/backend`)

The backend is built with FastAPI and handles the core RAG logic and LLM interaction.

### Technologies
- **FastAPI**: Modern, fast web framework for building APIs.
- **ChromaDB**: Vector database for storing and retrieving Islamic context.
- **Sentence-Transformers**: For generating embeddings.
- **PyDocx**: For handling report generation.

### Setup
1. Navigate to the `backend` directory:
   ```bash
   cd backend
   ```
2. Create and activate a virtual environment:
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Run the server:
   ```bash
   uvicorn main:app --reload
   ```

---

## Frontend (`/reactislamic`)

The frontend is a Vite-powered React application providing a user-friendly chat interface.

### Technologies
- **React (v19)**: Latest React features for a dynamic UI.
- **Vite**: Next-generation frontend tooling.
- **Web Speech API**: For real-time speech-to-text functionality.

### Setup
1. Navigate to the `reactislamic` directory:
   ```bash
   cd reactislamic
   ```
2. Install dependencies:
   ```bash
   npm install
   ```
3. Run the development server:
   ```bash
   npm run dev
   ```

---

## How it Works

1. **Query**: The user asks a question via text or speech in the React frontend.
2. **Retrieval**: The FastAPI backend receives the query and uses ChromaDB to find the most relevant Islamic text snippets.
3. **Generation**: The retrieved context is passed to a local LLM, which generates a coherent and accurate answer.
4. **Response**: The answer is sent back to the frontend and displayed to the user.

## Contributing

Please ensure that you do not commit sensitive information like `.env` files or large databases. Use the provided `.gitignore` files in both the root and subdirectories.

## License

Internal Internship Project.
