# Local RAG System for IPCC AR6 Documents

A complete Retrieval-Augmented Generation pipeline using:
- **LangChain** (Chunking, Retrieval, QA Chain)
- **Ollama** (Embeddings with `nomic-embed-text`, Generation with `llama3.1`)
- **ChromaDB** (Vector Database)
- **FastAPI** (Backend API Endpoint)
- **Streamlit** (Frontend Interface)

## Installation
1. Install [Ollama](https://ollama.com/) locally and start the daemon.
2. `ollama pull nomic-embed-text:latest`
3. `ollama pull llama3.1`
4. Setup virtual env appropriately.
5. Install dependencies: `pip install -r requirements.txt`

## Execution
Run each module sequentially:
```bash
python ingest.py
python embeddings.py
uvicorn app:app --reload --port 8000
```
In a new terminal:
```bash
streamlit run ui_streamlit.py
```