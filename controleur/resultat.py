"""
Module resultat.py

Définit la classe Resultat : un objet de retour standardisé utilisé par
TOUTES les méthodes du contrôleur qui modifient des données. Cela évite à la
Vue de devoir gérer des exceptions directement - elle se contente de tester
`if resultat.succes:` puis d'afficher `resultat.message`.
"""


class Resultat:
    """Représente le résultat d'une opération demandée au contrôleur."""

    def __init__(self, succes: bool, message: str = "", donnee=None):
        self.succes = succes
        self.message = message
        self.donnee = donnee  # objet métier créé/concerné par l'opération (optionnel)

    def __bool__(self):
        """Permet d'écrire `if resultat:` directement dans la Vue."""
        return self.succes

    def __str__(self):
        return self.message

    def __repr__(self):
        return f"Resultat(succes={self.succes}, message={self.message!r})"
