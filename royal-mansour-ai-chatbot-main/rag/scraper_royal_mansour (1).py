"""
Script d'exemple pour scraper des pages du site royalmansour.com
et structurer le contenu en chunks JSON prêts pour l'indexation RAG.

Usage:
    python scraper_royal_mansour.py

Dépendances:
    pip install requests beautifulsoup4
"""

import json
import time
import requests
from bs4 import BeautifulSoup

# 1. Liste complète des pages du site Royal Mansour Marrakech (version EN)
PAGES = [
    # Présentation générale
    {"url": "https://www.royalmansour.com/en/marrakech/", "categorie": "presentation"},

    # Riads / hébergement
    {"url": "https://www.royalmansour.com/en/marrakech/riads/", "categorie": "hebergement"},
    {"url": "https://www.royalmansour.com/en/marrakech/riads/superior-riad/", "categorie": "hebergement"},
    {"url": "https://www.royalmansour.com/en/marrakech/riads/premier-riad/", "categorie": "hebergement"},
    {"url": "https://www.royalmansour.com/en/marrakech/riads/privilege-riad/", "categorie": "hebergement"},
    {"url": "https://www.royalmansour.com/en/marrakech/riads/prestige-riad/", "categorie": "hebergement"},
    {"url": "https://www.royalmansour.com/en/marrakech/riads/grand-riad/", "categorie": "hebergement"},

    # Restauration
    {"url": "https://www.royalmansour.com/en/marrakech/dining/", "categorie": "restauration"},
    {"url": "https://www.royalmansour.com/en/marrakech/dining/la-grande-brasserie/", "categorie": "restauration"},
    {"url": "https://www.royalmansour.com/en/marrakech/dining/sesamo/", "categorie": "restauration"},
    {"url": "https://www.royalmansour.com/en/marrakech/dining/la-grande-table-marocaine/", "categorie": "restauration"},
    {"url": "https://www.royalmansour.com/en/marrakech/dining/jardin-restaurant/", "categorie": "restauration"},
    {"url": "https://www.royalmansour.com/en/marrakech/dining/afternoon-tea/", "categorie": "restauration"},
    {"url": "https://www.royalmansour.com/en/marrakech/dining/the-private-tables/", "categorie": "restauration"},
    {"url": "https://www.royalmansour.com/en/marrakech/dining/the-bars/", "categorie": "restauration"},

    # Jardin & piscine
    {"url": "https://www.royalmansour.com/en/marrakech/le-jardin-pool/", "categorie": "jardin_piscine"},

    # Spa & bien-être
    {"url": "https://www.royalmansour.com/en/marrakech/spa-wellness/", "categorie": "spa"},
    {"url": "https://www.royalmansour.com/en/marrakech/spa-wellness/treatments-menu/", "categorie": "spa"},
    {"url": "https://www.royalmansour.com/en/marrakech/spa-wellness/hammam/", "categorie": "spa"},

    # Ateliers signature
    {"url": "https://www.royalmansour.com/en/marrakech/signature-workshops/", "categorie": "activites"},
    {"url": "https://www.royalmansour.com/en/marrakech/signature-workshops/cooking-workshops/", "categorie": "activites"},
    {"url": "https://www.royalmansour.com/en/marrakech/signature-workshops/patisserie-workshops/", "categorie": "activites"},
    {"url": "https://www.royalmansour.com/en/marrakech/signature-workshops/mixology-workshops/", "categorie": "activites"},

    # Événements
    {"url": "https://www.royalmansour.com/en/marrakech/events/", "categorie": "evenements"},

    # Kids
    {"url": "https://www.royalmansour.com/en/marrakech/kids/", "categorie": "kids"},

    # Découverte de Marrakech
    {"url": "https://www.royalmansour.com/en/marrakech/visit-marrakech/", "categorie": "activites"},

    # Offres
    {"url": "https://www.royalmansour.com/en/marrakech/offers/", "categorie": "offres"},

    # Boutique gourmet
    {"url": "https://www.royalmansour.com/en/marrakech/shop/", "categorie": "boutique"},

    # Contact
    {"url": "https://www.royalmansour.com/en/marrakech/contact/", "categorie": "contact"},
]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; RoyalMansourBot/1.0; usage interne)"
}


def scraper_page(url: str) -> str:
    """Télécharge une page et en extrait le texte principal."""
    response = requests.get(url, headers=HEADERS, timeout=15)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")

    # Supprimer les éléments non pertinents (menu, footer, scripts, cookies...)
    for balise in soup(["script", "style", "nav", "footer", "header", "noscript"]):
        balise.decompose()

    # Cibler le contenu principal (à ajuster selon la structure réelle du site)
    contenu = soup.find("main") or soup.body
    texte = contenu.get_text(separator="\n", strip=True)

    return texte


def decouper_en_chunks(texte: str, taille_max: int = 500) -> list[str]:
    """Découpe un texte long en chunks d'environ `taille_max` mots."""
    mots = texte.split()
    chunks = []
    for i in range(0, len(mots), taille_max):
        chunk = " ".join(mots[i:i + taille_max])
        chunks.append(chunk)
    return chunks


def main():
    documents = []

    for page in PAGES:
        print(f"Scraping: {page['url']}")
        try:
            texte = scraper_page(page["url"])
        except Exception as e:
            print(f"  Erreur sur {page['url']}: {e}")
            continue

        chunks = decouper_en_chunks(texte)
        for idx, chunk in enumerate(chunks):
            documents.append({
                "id": f"{page['categorie']}_{idx}",
                "categorie": page["categorie"],
                "source_url": page["url"],
                "langue": "fr",
                "contenu": chunk,
            })

        # Pause polie entre les requêtes pour ne pas surcharger le serveur
        time.sleep(1)

    # Sauvegarde en JSON, prêt pour l'étape d'indexation dans la base vectorielle
    with open("royal_mansour_data.json", "w", encoding="utf-8") as f:
        json.dump(documents, f, ensure_ascii=False, indent=2)

    print(f"\n{len(documents)} chunks générés -> royal_mansour_data.json")


if __name__ == "__main__":
    main()
