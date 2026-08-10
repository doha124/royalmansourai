from __future__ import annotations
from pathlib import Path
import joblib
from typing import Iterable, List

from sentence_transformers import SentenceTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import LabelEncoder


class IntentClassifier:
    DEFAULT_MODEL = "paraphrase-multilingual-MiniLM-L12-v2"

    def __init__(self, embedding_model: str | None = None):
        self.embedding_model_name = embedding_model or self.DEFAULT_MODEL
        self.embedder = SentenceTransformer(self.embedding_model_name)
        self.clf: LogisticRegression | None = None
        self.le: LabelEncoder | None = None

    def fit(self, texts: Iterable[str], labels: Iterable[str]):
        X = self.embedder.encode(list(texts), show_progress_bar=False)
        self.le = LabelEncoder()
        y = self.le.fit_transform(list(labels))
        self.clf = LogisticRegression(max_iter=1000)
        self.clf.fit(X, y)

    def predict(self, text: str) -> str:
        if self.clf is None or self.le is None:
            raise RuntimeError("Model not trained or loaded")
        emb = self.embedder.encode([text], show_progress_bar=False)
        pred = self.clf.predict(emb)[0]
        return self.le.inverse_transform([pred])[0]

    def predict_proba(self, text: str) -> dict[str, float]:
        if self.clf is None or self.le is None:
            raise RuntimeError("Model not trained or loaded")
        emb = self.embedder.encode([text], show_progress_bar=False)
        probs = self.clf.predict_proba(emb)[0]
        labels = self.le.inverse_transform(list(range(len(probs))))
        return {lab: float(p) for lab, p in zip(labels, probs)}

    def save(self, path: str | Path) -> None:
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump({"clf": self.clf, "le": self.le, "embedder_name": self.embedding_model_name}, path)

    @classmethod
    def load(cls, path: str | Path) -> "IntentClassifier":
        data = joblib.load(path)
        obj = cls(embedding_model=data.get("embedder_name"))
        obj.clf = data.get("clf")
        obj.le = data.get("le")
        return obj
