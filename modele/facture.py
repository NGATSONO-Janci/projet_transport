"""
Module facture.py

Définit la classe Facture, générée automatiquement lors de la réservation
d'un billet (relation de composition : une Facture est rattachée à un Billet).
"""

from datetime import date


class Facture:
    """Représente une facture émise pour un billet vendu."""

    _compteur_id = 0

    def __init__(self, billet, montant: float = None):
        Facture._compteur_id += 1
        self._numero = Facture._compteur_id
        self._billet = billet
        self._montant = montant if montant is not None else billet.prix
        self._date = date.today()

    @property
    def numero(self):
        return self._numero

    @property
    def billet(self):
        return self._billet

    @property
    def montant(self):
        return self._montant

    def generer_recu(self) -> str:
        """Construit un texte de reçu prêt à être affiché ou imprimé."""
        return (
            f"--- FACTURE #{self._numero} ---\n"
            f"Date       : {self._date.isoformat()}\n"
            f"Passager   : {self._billet.passager.nom}\n"
            f"Trajet     : {self._billet.trajet.ville_depart} -> {self._billet.trajet.ville_arrivee}\n"
            f"Véhicule   : {self._billet.trajet.vehicule.type_vehicule()}\n"
            f"Montant    : {self._montant} FCFA\n"
            f"-------------------------"
        )

    def to_dict(self) -> dict:
        return {
            "numero": self._numero,
            "billet_numero": self._billet.numero,
            "montant": self._montant,
            "date": self._date.isoformat(),
        }

    @classmethod
    def depuis_dict(cls, d: dict, billet) -> "Facture":
        """Reconstruit une Facture à partir d'un dictionnaire JSON, sans repasser par le constructeur."""
        facture = cls.__new__(cls)
        facture._numero = d["numero"]
        facture._billet = billet
        facture._montant = d["montant"]
        facture._date = date.fromisoformat(d["date"])

        if d["numero"] > cls._compteur_id:
            cls._compteur_id = d["numero"]

        return facture

    def __str__(self):
        return self.generer_recu()
