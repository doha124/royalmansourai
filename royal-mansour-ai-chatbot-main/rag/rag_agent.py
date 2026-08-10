from tester_recherche import rechercher_documents
from generation import generer_reponse
from predefined_utils import find_predefined_answer

# Seuil minimal de similarité pour considérer une réponse pertinente.
SEUIL_SIMILARITE = 0.25

MESSAGE_FALLBACK = (
    "Je n'ai pas cette information à disposition. "
    "N'hésitez pas à contacter notre équipe au +212 (0) 529 80 80 80 "
    "pour toute question complémentaire."
)


def traiter_question(question):

    reponse_predefinie = find_predefined_answer(question)
    if reponse_predefinie:
        return reponse_predefinie

    documents, scores = rechercher_documents(question)

    meilleure_similarite = scores[0]
    print(f"(debug) meilleure similarité : {meilleure_similarite:.4f}")

    if meilleure_similarite < SEUIL_SIMILARITE:
        return MESSAGE_FALLBACK

    reponse = generer_reponse(question, documents)

    return reponse


if __name__ == "__main__":
    question = input("Posez votre question : ")
    reponse = traiter_question(question)
    print("\nRéponse :\n")
    print(reponse)
