"""
Module passager.py

Définit la classe Passager. Un passager possède une liste de billets réservés
(relation de composition simple) et un identifiant unique (utilisé comme clé
pour relier proprement les billets à leur passager lors de la sauvegarde JSON).
"""


class Passager:
    """Représente un passager pouvant réserver des billets sur des trajets."""

    _compteur_id = 0  # attribut de classe : génère des identifiants uniques

    def __init__(self, nom: str, telephone: str):
        Passager._compteur_id += 1
        self._id = Passager._compteur_id
        self._nom = nom
        self._telephone = telephone
        self._billets = []  # liste des billets réservés par ce passager

    @property
    def id(self):
        return self._id

    @property
    def nom(self):
        return self._nom

    @property
    def telephone(self):
        return self._telephone

    @property
    def billets(self):
        return list(self._billets)  # copie défensive : on protège la liste interne

    def ajouter_billet(self, billet):
        self._billets.append(billet)

    def to_dict(self) -> dict:
        return {"id": self._id, "nom": self._nom, "telephone": self._telephone}

    @classmethod
    def depuis_dict(cls, d: dict) -> "Passager":
        """Reconstruit un Passager à partir d'un dictionnaire JSON, en restaurant son id d'origine."""
        passager = cls(d["nom"], d["telephone"])
        passager._id = d["id"]
        return passager

    def __str__(self):
        return f"{self._nom} ({self._telephone}) - {len(self._billets)} billet(s)"
