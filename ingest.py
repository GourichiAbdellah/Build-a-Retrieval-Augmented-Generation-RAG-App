import os, glob, json
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

def load_and_split(pdf_path, chunk_size=1000, chunk_overlap=200):
    """
    Charge un PDF et le découpe en chunks.
    - chunk_size    : taille max de chaque chunk en caractères
    - chunk_overlap : chevauchement entre chunks consécutifs
    """
    loader = PyPDFLoader(pdf_path)
    docs = loader.load()
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap
    )
    split_docs = splitter.split_documents(docs)
    return split_docs

def main():
    os.makedirs("chunks", exist_ok=True)
    pdf_files = glob.glob("data/*.pdf")

    if not pdf_files:
        print("Aucun PDF trouvé dans data/. Placez vos PDFs IPCC dans ce dossier.")
        return

    for p in pdf_files:
        print(f"Processing: {p}")
        docs = load_and_split(p)
        print(f"  → {len(docs)} chunks générés")

        out = [{"page_content": d.page_content, "metadata": d.metadata} for d in docs]
        fn = os.path.join("chunks", os.path.basename(p) + ".json")

        with open(fn, "w", encoding="utf8") as f:
            json.dump(out, f, ensure_ascii=False, indent=2)
        print(f"  → Sauvegardé : {fn}")

if __name__ == "__main__":
    main()