# Comparaison de frameworks avec LlamaIndex (Exercice 6)
import os, json
from llama_index.core import VectorStoreIndex, SimpleDirectoryReader, Settings
from llama_index.embeddings.ollama import OllamaEmbedding
from llama_index.llms.ollama import Ollama

# 1. Configuration LLM et Embeddings via Ollama
Settings.llm = Ollama(model="llama3.1", request_timeout=60.0)
Settings.embed_model = OllamaEmbedding(model_name="nomic-embed-text:latest")

def analyze_with_llamaindex():
    print("Initialisation LlamaIndex...")
    
    # 2. Ingest (SimpleDirectoryReader fait abstraction du textsplitter)
    documents = SimpleDirectoryReader("./data").load_data()
    print(f"Chargé {len(documents)} pages de documents")

    # 3. Vector DB et Index (Géré sous le capot par défaut avec dict en mémoire)
    # LlamaIndex découpe, génère les embeddings et les stocke en 1 ligne
    index = VectorStoreIndex.from_documents(documents)
    
    # 4. Moteur de recherche et QA
    query_engine = index.as_query_engine(
        similarity_top_k=4, 
        response_mode="compact" # ou "tree_summarize"
    )

    query = "What are the primary drivers of climate change according to the report?"
    print(f"Query: {query}")
    
    # 5. Résultat
    response = query_engine.query(query)
    print("\n--- Réponse LlamaIndex ---")
    print(response)
    print("\n--- Sources utilisées ---")
    for node in response.source_nodes:
        print(f"File: {node.node.metadata.get('file_name')} - Page: {node.node.metadata.get('page_label')}")

if __name__ == "__main__":
    analyze_with_llamaindex()

"""
Ergonomie / Comparaison :
1. LlamaIndex est beaucoup plus orienté 'Data-to-LLM' et cache la complexité 
   (chunks, retrievers, DB).
2. `SimpleDirectoryReader` automatise toutes les extensions de fichiers et le text splitting.
3. LangChain exige d'assembler la chain (Retriever -> Prompt -> LLM) manuellement, 
   ce qui est idéal pour de la flexibilité mais LlamaIndex est beaucoup plus concis 
   pour un RAG prêt à l'emploi.
"""