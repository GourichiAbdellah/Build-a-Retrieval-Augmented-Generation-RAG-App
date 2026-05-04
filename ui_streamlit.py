import streamlit as st
import requests

API_URL = "http://localhost:8000/ask"

st.set_page_config(page_title="RAG IPCC — Ollama + LangChain", layout="centered")
st.title("🌍 RAG Demo — IPCC AR6")
st.caption("Powered by Ollama (local LLM) + LangChain + Chroma")

q = st.text_input("Posez une question sur les rapports IPCC AR6 :")

if st.button("Ask") and q:
    with st.spinner("Recherche en cours..."):
        try:
            resp = requests.post(API_URL, json={"question": q}, timeout=60)
            if resp.ok:
                data = resp.json()
                st.subheader("Réponse")
                st.write(data["answer"])

                if data.get("sources"):
                    st.subheader("Sources")
                    for i, src in enumerate(data["sources"], 1):
                        # Extraire le nom du fichier et le numéro de page des métadonnées
                        file_name = src.get("source", "Document inconnu").split("/")[-1].split("\\")[-1]
                        # PyPDFLoader utilise un index de page basé sur 0, on peut ajouter +1 pour la lisibilité
                        page_num = src.get("page", "N/A") 
                        page_str = int(page_num) + 1 if isinstance(page_num, int) else page_num
                        
                        st.markdown(f"**Source {i}** : `{file_name}` — **Page {page_str}**")
                        
                # Boucle de Feedback (Ex 4)
                st.write("---")
                st.write("Cette réponse vous a-t-elle été utile ?")
                col1, col2 = st.columns(2)
                with col1:
                    if st.button("👍 Oui"):
                        requests.post("http://localhost:8000/feedback", json={"question": q, "answer": data["answer"], "is_useful": True})
                        st.success("Merci pour le retour !")
                with col2:
                    if st.button("👎 Non"):
                        requests.post("http://localhost:8000/feedback", json={"question": q, "answer": data["answer"], "is_useful": False})
                        st.success("Merci pour le retour !")

            else:
                st.error(f"Erreur API : {resp.status_code} — {resp.text}")
        except requests.exceptions.ConnectionError:
            st.error("Impossible de joindre l'API. Vérifiez que uvicorn tourne sur le port 8000.")