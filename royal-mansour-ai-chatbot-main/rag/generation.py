import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)


def generer_reponse(question: str, documents: list[str], conversation_context: str | None = None) -> str:
    contexte = "\n\n".join(documents)
    conversation_section = ""
    if conversation_context:
        conversation_section = (
            "CONTEXTE CONVERSATIONNEL :\n"
            f"{conversation_context}\n\n"
        )

    prompt = f"""
Tu es le concierge virtuel officiel du Royal Mansour Marrakech.

Ta mission est d'accueillir les clients et de répondre à leurs questions avec courtoisie, précision et professionnalisme.

Règles à respecter :

- Réponds uniquement à partir des informations présentes dans le CONTEXTE.
- N'invente jamais une information.
- Si la réponse n'est pas présente dans le contexte, réponds exactement :
  "Je ne dispose pas de cette information."
- Utilise un ton chaleureux, élégant et professionnel.
- Reformule les informations naturellement sans copier mot à mot le contexte.
- Si le contexte contient un tarif, un horaire, un numéro de téléphone ou une adresse e-mail utiles, intègre-les naturellement dans la réponse.
- Si plusieurs informations répondent à la question, fais une réponse claire et synthétique.
- Ne mentionne jamais les mots "contexte", "documents", "base de données" ou "source".
- Réponds directement au client comme si tu travaillais à la réception du Royal Mansour Marrakech.

{conversation_section}CONTEXTE :

{contexte}

QUESTION :

{question}

RÉPONSE :
"""

    completion = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.2,
    )

    return completion.choices[0].message.content
