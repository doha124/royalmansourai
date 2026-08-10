import math
import re
from pathlib import Path
import chromadb
from sentence_transformers import SentenceTransformer

BASE_DIR = Path(__file__).resolve().parent

DOSSIER_BASE_VECTORIELLE = str(BASE_DIR / "chroma_db")
NOM_COLLECTION = "royal_mansour"
NOM_MODELE_EMBEDDING = "paraphrase-multilingual-MiniLM-L12-v2"
MODELE = SentenceTransformer(NOM_MODELE_EMBEDDING)


def tokenize(text: str) -> list[str]:
    return re.findall(r"\w+", text.lower())


def lexical_overlap(question: str, document: str) -> float:
    q_tokens = set(tokenize(question))
    d_tokens = set(tokenize(document))
    if not q_tokens:
        return 0.0
    return len(q_tokens & d_tokens) / len(q_tokens)


def cosine_similarity(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(y * y for y in b))
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return dot / (norm_a * norm_b)


def rechercher_documents(question, n_results=3):
    client = chromadb.PersistentClient(path=DOSSIER_BASE_VECTORIELLE)

    print("Base utilisée :", DOSSIER_BASE_VECTORIELLE)
    print("Collections disponibles :", [c.name for c in client.list_collections()])

    collection = client.get_collection(NOM_COLLECTION)

    embedding_question = MODELE.encode([question], show_progress_bar=False).tolist()
    candidate_count = max(n_results * 3, 6)

    resultats = collection.query(
        query_embeddings=embedding_question,
        n_results=candidate_count,
        include=["documents", "distances", "embeddings"],
    )

    documents = resultats["documents"][0]
    distances = resultats["distances"][0]
    embeddings = resultats["embeddings"][0]

    scored = []
    for doc, dist, emb in zip(documents, distances, embeddings):
        sim = cosine_similarity(embedding_question[0], emb)
        lexical = lexical_overlap(question, doc)
        score = 0.85 * sim + 0.15 * lexical
        scored.append((score, doc, dist))

    scored.sort(key=lambda item: item[0], reverse=True)
    top = scored[:n_results]

    documents = [item[1] for item in top]
    scores = [item[0] for item in top]

    return documents, scores
