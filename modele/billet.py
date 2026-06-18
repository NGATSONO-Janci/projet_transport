"""
Module billet.py

Définit la classe Billet, qui associe un Passager à un Trajet, avec un prix
calculé via le polymorphisme de Vehicule.calculer_cout_trajet().
"""


class Billet:
    """Représente un billet de réservation pour un passager sur un trajet donné."""

    _compteur_id = 0

    def __init__(self, trajet, passager, prix: float):
        Billet._compteur_id += 1
        self._numero = Billet._compteur_id
        self._trajet = trajet
        self._passager = passager
        self._prix = prix
        self._statut = "réservé"  # réservé | annulé

    @property
    def numero(self):
        return self._numero

    @property
    def trajet(self):
        return self._trajet

    @property
    def passager(self):
        return self._passager

    @property
    def prix(self):
        return self._prix

    @property
    def statut(self):
        return self._statut

    def annuler(self):
        """Annule le billet (le revenu de ce billet ne sera plus compté)."""
        self._statut = "annulé"

    def to_dict(self) -> dict:
        return {
            "numero": self._numero,
            "trajet_id": self._trajet.id,
            "passager_id": self._passager.id,
            "passager_nom": self._passager.nom,
            "prix": self._prix,
            "statut": self._statut,
        }

    @classmethod
    def depuis_dict(cls, d: dict, trajet, passager) -> "Billet":
        """
        Reconstruit un Billet à partir d'un dictionnaire JSON, sans repasser
        par le constructeur (le billet a déjà été validé lors de sa création).
        """
        billet = cls.__new__(cls)
        billet._numero = d["numero"]
        billet._trajet = trajet
        billet._passager = passager
        billet._prix = d["prix"]
        billet._statut = d["statut"]

        if d["numero"] > cls._compteur_id:
            cls._compteur_id = d["numero"]

        return billet

    def __str__(self):
        return (f"Billet #{self._numero} - {self._passager.nom} - "
                f"Trajet #{self._trajet.id} ({self._trajet.ville_depart} -> {self._trajet.ville_arrivee}) "
                f"- {self._prix} FCFA - {self._statut}")
