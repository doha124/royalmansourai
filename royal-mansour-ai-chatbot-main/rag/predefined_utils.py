import re
from predefined_answers import PREDEFINED_RESPONSES


def normalize(text: str) -> str:
    text = text.lower().strip()
    text = re.sub(r"[^a-z0-9àâäçéèêëîïôöùûüÿœæ '-]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text


def find_predefined_answer(question: str) -> str | None:
    normalized_question = normalize(question)

    for item in PREDEFINED_RESPONSES:
        for q in item["questions"]:
            if normalize(q) == normalized_question:
                return item["answer"]

    return None
