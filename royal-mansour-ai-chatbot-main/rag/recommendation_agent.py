def recommander(demande):

    demande = demande.lower()

    # Séjour romantique
    if any(mot in demande for mot in ["couple", "romantique", "lune de miel", "épouse", "mari"]):
        return (
            "Pour un séjour romantique, je vous recommande le restaurant Sesamo, "
            "La Grande Table Marocaine ainsi qu'un soin au Spa Royal Mansour. "
            "Vous pouvez également découvrir notre offre 'Romance' pour les séjours en couple."
        )

    # Famille
    elif any(mot in demande for mot in ["famille", "enfant", "enfants", "kids"]):
        return (
            "Pour un séjour en famille, je vous recommande un Riad Privilège à deux chambres, "
            "le Kids Club 'Le Jardin de Lila', ainsi que les jardins et la piscine."
        )

    # Spa
    elif any(mot in demande for mot in ["spa", "massage", "bien-être", "detente", "détente", "hammam"]):
        return (
            "Je vous recommande de découvrir le Spa Royal Mansour, ses hammams signature, "
            "ses soins du visage et du corps ainsi que ses programmes bien-être personnalisés."
        )

    # Restaurant italien
    elif any(mot in demande for mot in ["italien", "pizza", "pâtes", "pates"]):
        return (
            "Je vous recommande le restaurant Sesamo, le restaurant italien du Royal Mansour Marrakech. "
            "Vous y découvrirez une cuisine italienne raffinée signée par le chef Massimiliano Alajmo."
        )

    # Restaurant marocain
    elif any(mot in demande for mot in ["marocain", "tajine", "couscous"]):
        return (
            "Je vous recommande La Grande Table Marocaine, "
            "le restaurant gastronomique marocain du Royal Mansour Marrakech."
        )

    # Restaurants en général
    elif any(mot in demande for mot in ["restaurant", "manger", "dîner", "déjeuner"]):
        return (
            "Le Royal Mansour propose plusieurs restaurants : "
            "Sesamo pour la cuisine italienne, "
            "La Grande Table Marocaine pour la gastronomie marocaine, "
            "La Grande Brasserie pour une cuisine française raffinée "
            "et Le Jardin pour une ambiance conviviale en plein air."
        )

    # Ateliers
    elif any(mot in demande for mot in ["atelier", "activité", "activite", "cours"]):
        return (
            "Je vous recommande de découvrir les ateliers signature du Royal Mansour : "
            "atelier de cuisine, atelier de pâtisserie, atelier de mixologie "
            "et atelier artistique."
        )

    # Cuisine
    elif "cuisine" in demande:
        return (
            "Si vous aimez cuisiner, je vous recommande l'atelier de cuisine "
            "où vous pourrez découvrir les spécialités marocaines et italiennes."
        )

    # Pâtisserie
    elif "pâtisserie" in demande or "patisserie" in demande:
        return (
            "Je vous recommande l'atelier de pâtisserie animé par les chefs pâtissiers du Royal Mansour."
        )

    # Mixologie
    elif "mixologie" in demande or "cocktail" in demande:
        return (
            "Je vous recommande l'atelier de mixologie, animé par le chef barman, "
            "pour apprendre à réaliser des cocktails et boissons bien-être."
        )

       # Piscine
    elif (
        "piscine" in demande
        or "nager" in demande
        or "baign" in demande
    ):
        return (
            "Je vous recommande de profiter du Jardin et de la piscine du Royal Mansour, "
            "un véritable havre de paix entouré d'une végétation luxuriante. "
            "Des formules Day Pass sont également proposées pour les visiteurs non-résidents."
        )

    # Visite Marrakech
    elif any(mot in demande for mot in ["marrakech", "visiter", "excursion", "atlas"]):
        return (
            "Je vous recommande de faire appel au service de conciergerie du Royal Mansour "
            "qui organise des visites personnalisées de Marrakech et de ses environs."
        )

    # Mariage
    elif "mariage" in demande:
        return (
            "Le Royal Mansour organise des mariages sur mesure dans un cadre d'exception. "
            "Notre équipe événementielle pourra vous accompagner dans l'organisation de votre cérémonie."
        )

    # Séminaire
    elif any(mot in demande for mot in ["séminaire", "seminaire", "conférence", "conference", "réunion", "reunion"]):
        return (
            "Le Royal Mansour dispose de salons élégants adaptés aux conférences, "
            "séminaires et réunions professionnelles."
        )

    # Fitness
    elif any(mot in demande for mot in ["sport", "fitness", "gym", "musculation"]):
        return (
            "Je vous recommande notre centre de fitness ouvert 24h/24 "
            "avec équipements modernes et coach personnel sur demande."
        )

    # Shopping
    elif any(mot in demande for mot in ["cadeau", "boutique", "souvenir"]):
        return (
            "Je vous recommande de visiter la Boutique Gourmande "
            "où vous trouverez des pâtisseries et spécialités artisanales du Royal Mansour."
        )

    # Hébergement
    elif any(mot in demande for mot in ["riad", "hébergement", "hebergement", "chambre", "suite"]):
        return (
            "Le Royal Mansour propose plusieurs catégories de riads privés : "
            "Riad Supérieur, Premier, Privilège, Prestige et Grand Riad, "
            "selon vos envies et la taille de votre séjour."
        )

    # Défaut
    else:
        return (
            "Je n'ai pas de recommandation spécifique pour cette demande. "
            "N'hésitez pas à me préciser si vous recherchez un restaurant, un spa, "
            "une activité, un hébergement ou un service particulier."
        )