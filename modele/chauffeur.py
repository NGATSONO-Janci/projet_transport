"""
Module chauffeur.py

Définit la classe Chauffeur, qui sera associée à un Vehicule lors d'un Trajet
(relation d'association/agrégation gérée dans trajet.py et compagnie.py).
"""

from .exceptions import PermisIncompatibleException


class Chauffeur:
    """Représente un chauffeur employé par la compagnie de transport."""

    # Correspondance type de véhicule -> type de permis requis
    PERMIS_REQUIS = {
        "Moto": "A",
        "Voiture": "B",
        "Camion": "C",
        "Bus": "D",
    }

    def __init__(self, nom: str, numero_permis: str, type_permis: str):
        self._nom = nom
        self._numero_permis = numero_permis
        self._type_permis = type_permis.upper()
        self._disponible = True

    # ---------------- Propriétés (encapsulation) ----------------

    @property
    def nom(self):
        return self._nom

    @property
    def numero_permis(self):
        return self._numero_permis

    @property
    def type_permis(self):
        return self._type_permis

    @property
    def disponible(self):
        return self._disponible

    @disponible.setter
    def disponible(self, valeur: bool):
        """
        Permet de fixer directement la disponibilité (utilisé notamment lors
        du rechargement depuis JSON, où l'on restaure un état déjà connu sans
        repasser par affecter_vehicule()/liberer()).
        """
        self._disponible = bool(valeur)

    # ---------------- Logique métier ----------------

    def peut_conduire(self, vehicule) -> bool:
        """Vérifie si le type de permis du chauffeur correspond au véhicule donné."""
        permis_necessaire = self.PERMIS_REQUIS.get(vehicule.type_vehicule())
        return self._type_permis == permis_necessaire

    def affecter_vehicule(self, vehicule):
        """Vérifie la compatibilité permis/véhicule puis marque le chauffeur comme occupé."""
        if not self.peut_conduire(vehicule):
            permis_necessaire = self.PERMIS_REQUIS.get(vehicule.type_vehicule())
            raise PermisIncompatibleException(
                f"{self._nom} possède un permis {self._type_permis}, "
                f"mais un permis {permis_necessaire} est requis pour conduire un {vehicule.type_vehicule()}."
            )
        self._disponible = False

    def liberer(self):
        """Rend le chauffeur à nouveau disponible (fin de trajet)."""
        self._disponible = True

    def to_dict(self) -> dict:
        return {
            "nom": self._nom,
            "numero_permis": self._numero_permis,
            "type_permis": self._type_permis,
            "disponible": self._disponible,
        }

    @classmethod
    def depuis_dict(cls, d: dict) -> "Chauffeur":
        """Reconstruit un Chauffeur à partir d'un dictionnaire JSON."""
        chauffeur = cls(d["nom"], d["numero_permis"], d["type_permis"])
        chauffeur.disponible = d["disponible"]
        return chauffeur

    def __str__(self):
        statut = "disponible" if self._disponible else "occupé"
        return f"{self._nom} (permis {self._type_permis}, {self._numero_permis}) - {statut}"
