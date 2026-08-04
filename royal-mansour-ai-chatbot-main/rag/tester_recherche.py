from pathlib import Path
import chromadb
from sentence_transformers import SentenceTransformer
 
BASE_DIR = Path(__file__).resolve().parent
 
DOSSIER_BASE_VECTORIELLE = str(BASE_DIR / "chroma_db")
NOM_COLLECTION = "royal_mansour"
NOM_MODELE_EMBEDDING = "paraphrase-multilingual-MiniLM-L12-v2"
 
 
def rechercher_documents(question, n_results=3):
    modele = SentenceTransformer(NOM_MODELE_EMBEDDING)
 
    client = chromadb.PersistentClient(path=DOSSIER_BASE_VECTORIELLE)
 
    print("Base utilisée :", DOSSIER_BASE_VECTORIELLE)
    print("Collections disponibles :", [c.name for c in client.list_collections()])
 
    collection = client.get_collection(NOM_COLLECTION)
 
    embedding_question = modele.encode([question]).tolist()
 
    resultats = collection.query(
        query_embeddings=embedding_question,
        n_results=n_results,
    )
 
    # On renvoie 2 choses maintenant : la liste des textes (comme avant),
    # et la liste des distances (nouveau, pour le fallback).
    documents = resultats["documents"][0]
    distances = resultats["distances"][0]
 
    return documents, distances