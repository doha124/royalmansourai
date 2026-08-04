from rag_agent import traiter_question


if __name__ == "__main__":

    question = input("Posez votre question : ")

    reponse = traiter_question(question)

    print("\nRéponse :\n")
    print(reponse)
