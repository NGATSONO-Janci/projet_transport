"""
Module gestion_json.py

Fonctions génériques de lecture/écriture de fichiers JSON, utilisées par
CompagnieTransport pour sauvegarder et recharger l'état complet de
l'application. Ce module ne connaît rien aux classes métier : il manipule
uniquement des structures Python "brutes" (listes/dictionnaires).
"""

import json
import os


def charger_json(chemin: str) -> list:
    """
    Lit un fichier JSON et retourne son contenu (une liste de dictionnaires
    dans notre cas). Si le fichier n'existe pas encore ou est vide, retourne
    une liste vide plutôt que de lever une erreur (utile au premier lancement
    de l'application, quand aucune donnée n'a encore été sauvegardée).
    """
    if not os.path.exists(chemin):
        return []

    with open(chemin, "r", encoding="utf-8") as fichier:
        contenu = fichier.read().strip()

    if not contenu:
        return []

    return json.loads(contenu)


def sauvegarder_json(chemin: str, donnees) -> None:
    """
    Écrit des données Python (liste ou dict) dans un fichier JSON.
    Crée automatiquement le dossier parent s'il n'existe pas encore.
    """
    dossier = os.path.dirname(chemin)
    if dossier and not os.path.exists(dossier):
        os.makedirs(dossier, exist_ok=True)

    with open(chemin, "w", encoding="utf-8") as fichier:
        json.dump(donnees, fichier, indent=2, ensure_ascii=False)