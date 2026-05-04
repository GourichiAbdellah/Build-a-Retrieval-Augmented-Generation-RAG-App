from fastapi import FastAPI
from pydantic import BaseModel
from langchain_ollama import ChatOllama, OllamaEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_classic.chains import RetrievalQA
from langchain_core.prompts import PromptTemplate
from langchain_classic.retrievers import ContextualCompressionRetriever
from langchain_classic.retrievers.document_compressors import CrossEncoderReranker
from langchain_community.cross_encoders import HuggingFaceCrossEncoder
import json

app = FastAPI(title="RAG IPCC API", version="1.0.0")

# --- Charger la Vector DB et configurer le retriever ---
embedding_fn = OllamaEmbeddings(model="nomic-embed-text:latest")
vectordb = Chroma(
    persist_directory="vectordb",
    embedding_function=embedding_fn
)
base_retriever = vectordb.as_retriever(
    search_type="similarity",
    search_kwargs={"k": 10}  # Récupérer plus pour le re-ranking (Ex 2)
)

# --- Re-ranking (Ex 2) ---
model = HuggingFaceCrossEncoder(model_name="cross-encoder/ms-marco-MiniLM-L-6-v2")
compressor = CrossEncoderReranker(model=model, top_n=3)
retriever = ContextualCompressionRetriever(
    base_compressor=compressor, base_retriever=base_retriever
)

# --- LLM local via Ollama ---
llm = ChatOllama(model="llama3.1", temperature=0.0)

# --- Amélioration du Prompt (Ex 3) ---
prompt = PromptTemplate.from_template(
    """Tu es un expert du changement climatique. Utilise uniquement le contexte suivant (qui est probablement en anglais) pour répondre précisément et de façon concise à la question en français.
Dès que tu affirmes un fait issu du contexte, cite le nom du document et le numéro de la page.
Si la réponse n'est pas dans le contexte, réponds simplement 'Je ne sais pas.'

Contexte:
{context}

Question: {question}
Réponse :"""
)

# --- Chaîne RAG ---
qa = RetrievalQA.from_chain_type(
    llm=llm,
    chain_type="stuff",
    retriever=retriever,
    return_source_documents=True,
    chain_type_kwargs={"prompt": prompt}
)

# --- Modèle de requête ---
class QueryIn(BaseModel):
    question: str

class FeedbackIn(BaseModel):
    question: str
    answer: str
    is_useful: bool

# --- Endpoint principal ---
@app.post("/ask")
def ask(q: QueryIn):
    result = qa.invoke({"query": q.question})
    return {
        "answer": result["result"],
        "sources": [doc.metadata for doc in result.get("source_documents", [])]
    }

# --- Boucle de feedback (Ex 4) ---
@app.post("/feedback")
def feedback(f: FeedbackIn):
    with open("feedback.log", "a", encoding="utf-8") as file:
        file.write(json.dumps(f.dict(), ensure_ascii=False) + "\n")
    return {"status": "ok", "message": "Feedback logged"}