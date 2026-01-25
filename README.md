<<<<<<< HEAD
<p align="center"><img src="images/rag_banner.png" alt="RAG-Powered AI Course Assistant banner" width="100%"></p>

# RAG-Powered AI Course Assistant

An interactive RAG assistant that answers questions from your course PDFs (e.g., IA_Course.pdf) using Gemini, LangChain, and Chroma.

## Quick Start
1. Clone and enter the project
  ```bash
  git clone https://github.com/<your-username>/rag-course-assistant.git
  cd rag-course-assistant
  ```
2. Create and activate a virtual environment
  ```bash
  python -m venv .venv
  .venv\Scripts\activate  # Windows
  ```
3. Install dependencies
  ```bash
  pip install -r requirements.txt
  ```
4. Add your API key in a `.env` file (not committed)
  ```bash
  GOOGLE_API_KEY=your_api_key_here
  ```
5. Add your course PDF(s) under `data/`
6. Build the vector store
  ```bash
  python ingest.py
  ```
7. Launch the Streamlit app
  ```bash
  streamlit run app.py
  ```

## How It Works
- Extracts text from PDFs (Docling loader via LangChain)
- Splits text into chunks, embeds with Gemini, and stores in Chroma
- Retrieves top chunks and feeds them with your question into a prompt
- Generates grounded answers with citations through the Streamlit UI

## Architecture (Mermaid)
```mermaid
graph TD
  A[PDF] --> B[Docling Extract]
  B --> C[LangChain Splitter]
  C --> D[Gemini Embeddings]
  D --> E[ChromaDB]
  U[User / Streamlit] --> Q[Embed Question]
  Q --> R[Chroma Retrieval]
  R --> P[Prompt Template]
  P --> L[Gemini Chat]
  L --> U
  E -. vectors .-> R
```

## Tech Stack
- Docling (via LangChain loaders) for PDF text extraction
- LangChain for the RAG pipeline
- Google Gemini API for chat + embeddings
- ChromaDB for local vector storage
- Streamlit for the chat UI

## Project Structure
- app.py — Streamlit chat interface
- ingest.py — PDF ingestion and vector store builder
- requirements.txt — dependencies
- data/ — place your PDFs here
- .chroma/ — persisted vector store
- images/ — assets (banner)

## Example Prompt
> Qu’est-ce que l’intelligence artificielle ?

The app responds with a grounded definition plus sources (file + page/line when available).

## Future Improvements
- Support multiple PDFs and collections
- Add conversational memory
- Deploy to Streamlit Community Cloud or Hugging Face Spaces
- Optional auth for private content

## Author
Yasmin Sebei — Computer Engineering Student

## References
- LangChain Docs
- Google AI Studio
- ChromaDB Docs
- Docling by IBM
- Streamlit Docs
=======
# RAG-course-assistant
AI Course Assistant using LangChain, Gemini, ChromaDB, Streamlit, and Docling (RAG pipeline)
>>>>>>> b5f976617ed225dec9d3203d848dfe25a4501d02
