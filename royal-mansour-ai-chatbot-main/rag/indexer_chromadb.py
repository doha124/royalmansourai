"""
Script d'indexation du dataset Royal Mansour dans une base vectorielle ChromaDB.

Usage:
    python indexer_chromadb.py

Dépendances:
    pip install chromadb sentence-transformers
"""

import json
import chromadb
from sentence_transformers import SentenceTransformer

FICHIER_DONNEES = "royal_mansour_data_clean.json"
DOSSIER_BASE_VECTORIELLE = "chroma_db"
NOM_COLLECTION = "royal_mansour"

# Modèle d'embedding multilingue (fonctionne bien en français)
NOM_MODELE_EMBEDDING = "paraphrase-multilingual-MiniLM-L12-v2"


def charger_donnees(chemin: str) -> list[dict]:
    with open(chemin, "r", encoding="utf-8") as f:
        return json.load(f)


def main():
    print("Chargement du dataset...")
    documents = charger_donnees(FICHIER_DONNEES)
    print(f"{len(documents)} chunks à indexer.")

    print("Chargement du modèle d'embedding (peut prendre 1-2 min la première fois)...")
    modele = SentenceTransformer(NOM_MODELE_EMBEDDING)

    print("Connexion à la base vectorielle locale ChromaDB...")
    client = chromadb.PersistentClient(path=DOSSIER_BASE_VECTORIELLE)

    # Recrée la collection à chaque lancement pour éviter les doublons
    try:
        client.delete_collection(NOM_COLLECTION)
    except Exception:
        pass
    collection = client.create_collection(NOM_COLLECTION)

    textes = [doc["contenu"] for doc in documents]
    ids = [doc["id"] for doc in documents]
    metadonnees = [
        {
            "categorie": doc.get("categorie", ""),
            "nom": doc.get("nom", ""),
            "source_url": doc.get("source_url", ""),
            "langue": doc.get("langue", "fr"),
        }
        for doc in documents
    ]

    print("Génération des embeddings...")
    embeddings = modele.encode(textes, show_progress_bar=True).tolist()

    print("Insertion dans ChromaDB...")
    collection.add(
        ids=ids,
        embeddings=embeddings,
        documents=textes,
        metadatas=metadonnees,
    )

    print(f"\nIndexation terminée : {len(documents)} chunks stockés dans '{DOSSIER_BASE_VECTORIELLE}/'.")


if __name__ == "__main__":
    main()
