from tester_recherche import rechercher_documents
from generation import generer_reponse

# Seuil calibré à partir des tests
SEUIL_DISTANCE = 28

MESSAGE_FALLBACK = (
    "Je n'ai pas cette information à disposition. "
    "N'hésitez pas à contacter notre équipe au +212 (0) 529 80 80 80 "
    "pour toute question complémentaire."
)


def traiter_question(question):

    documents, distances = rechercher_documents(question)

    meilleure_distance = distances[0]
    print(f"(debug) meilleure distance : {meilleure_distance:.4f}")

    if meilleure_distance > SEUIL_DISTANCE:
        return MESSAGE_FALLBACK

    reponse = generer_reponse(question, documents)

    return reponse