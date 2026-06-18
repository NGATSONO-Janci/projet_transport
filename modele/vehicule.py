"""
Module vehicule.py

Définit la classe abstraite Vehicule et ses quatre sous-classes concrètes :
Voiture, Moto, Bus, Camion.

Concepts POO démontrés ici :
- Abstraction      : Vehicule hérite de ABC, méthodes abstraites -> jamais instanciée directement.
- Encapsulation    : attributs privés (préfixe _) accessibles via des @property.
- Héritage         : Voiture, Moto, Bus, Camion héritent de Vehicule.
- Polymorphisme    : calculer_cout_trajet() et type_vehicule() ont un comportement
                      différent selon la sous-classe, mais s'appellent de la même façon.
"""

from abc import ABC, abstractmethod
from .exceptions import CapaciteDepasseeException


class Vehicule(ABC):
    """Classe abstraite représentant un véhicule générique de la compagnie."""

    # Attribut de classe : compte le nombre total de véhicules créés (partagé par toutes les instances)
    _compteur_vehicules = 0

    ETATS_VALIDES = {"disponible", "en trajet", "maintenance"}

    def __init__(self, immatriculation: str, marque: str, modele: str,
                 capacite: int, vitesse_max: float):
        if capacite <= 0:
            raise ValueError("La capacité doit être strictement positive.")
        if vitesse_max <= 0:
            raise ValueError("La vitesse maximale doit être strictement positive.")

        # Attributs encapsulés (privés)
        self._immatriculation = immatriculation
        self._marque = marque
        self._modele = modele
        self._capacite = capacite
        self._vitesse_max = vitesse_max
        self._etat = "disponible"

        Vehicule._compteur_vehicules += 1

    # ---------------- Propriétés (encapsulation) ----------------

    @property
    def immatriculation(self):
        return self._immatriculation

    @property
    def marque(self):
        return self._marque

    @property
    def modele(self):
        return self._modele

    @property
    def capacite(self):
        return self._capacite

    @property
    def vitesse_max(self):
        return self._vitesse_max

    @property
    def etat(self):
        return self._etat

    @etat.setter
    def etat(self, nouvel_etat: str):
        if nouvel_etat not in self.ETATS_VALIDES:
            raise ValueError(f"État invalide '{nouvel_etat}'. Valeurs possibles : {self.ETATS_VALIDES}")
        self._etat = nouvel_etat

    # ---------------- Méthodes abstraites (abstraction + polymorphisme) ----------------

    @abstractmethod
    def calculer_cout_trajet(self, distance: float) -> float:
        """Calcule le coût d'un trajet selon le type de véhicule. Redéfinie dans chaque sous-classe."""
        raise NotImplementedError

    @abstractmethod
    def type_vehicule(self) -> str:
        """Retourne le type de véhicule sous forme de texte (ex: 'Bus'). Utilisé pour l'affichage et le JSON."""
        raise NotImplementedError

    # ---------------- Méthodes communes à tous les véhicules ----------------

    def verifier_capacite(self, nombre_unites: int):
        """Vérifie que la demande (passagers ou charge) ne dépasse pas la capacité du véhicule."""
        if nombre_unites > self._capacite:
            raise CapaciteDepasseeException(
                f"Capacité dépassée sur ce {self.type_vehicule()} : "
                f"{nombre_unites} demandé(s), {self._capacite} disponible(s)."
            )

    def afficher_info(self) -> str:
        """Affiche les informations générales du véhicule."""
        return (f"[{self.type_vehicule()}] {self._marque} {self._modele} "
                f"({self._immatriculation}) - Capacité: {self._capacite} - "
                f"Vitesse max: {self._vitesse_max} km/h - État: {self._etat}")

    @classmethod
    def compter_total(cls) -> int:
        """Méthode de classe : retourne le nombre total de véhicules créés depuis le lancement du programme."""
        return cls._compteur_vehicules

    def to_dict(self) -> dict:
        """Sérialise le véhicule en dictionnaire (pour sauvegarde JSON)."""
        return {
            "type": self.type_vehicule(),
            "immatriculation": self._immatriculation,
            "marque": self._marque,
            "modele": self._modele,
            "capacite": self._capacite,
            "vitesse_max": self._vitesse_max,
            "etat": self._etat,
        }

    # ---------------- Méthodes spéciales (surcharge d'opérateurs) ----------------

    def __str__(self):
        return self.afficher_info()

    def __eq__(self, other):
        if not isinstance(other, Vehicule):
            return NotImplemented
        return self._immatriculation == other._immatriculation

    def __lt__(self, other):
        if not isinstance(other, Vehicule):
            return NotImplemented
        return self._vitesse_max < other._vitesse_max


class Voiture(Vehicule):
    """Véhicule léger destiné au transport de quelques passagers."""

    TARIF_KM = 150  # tarif en FCFA par km

    def __init__(self, immatriculation, marque, modele, vitesse_max=180, capacite=4):
        super().__init__(immatriculation, marque, modele, capacite, vitesse_max)

    def calculer_cout_trajet(self, distance: float) -> float:
        return distance * self.TARIF_KM

    def type_vehicule(self) -> str:
        return "Voiture"


class Moto(Vehicule):
    """Véhicule à deux roues, capacité réduite, tarif économique."""

    TARIF_KM = 75  # tarif en FCFA par km

    def __init__(self, immatriculation, marque, modele, vitesse_max=120, capacite=2):
        super().__init__(immatriculation, marque, modele, capacite, vitesse_max)

    def calculer_cout_trajet(self, distance: float) -> float:
        return distance * self.TARIF_KM

    def type_vehicule(self) -> str:
        return "Moto"


class Bus(Vehicule):
    """Véhicule de grande capacité destiné au transport collectif de passagers."""

    TARIF_KM = 50  # tarif en FCFA par km (par place vendue, géré au niveau du Trajet/Billet)

    def __init__(self, immatriculation, marque, modele, vitesse_max=100, capacite=50):
        super().__init__(immatriculation, marque, modele, capacite, vitesse_max)

    def calculer_cout_trajet(self, distance: float) -> float:
        return distance * self.TARIF_KM

    def type_vehicule(self) -> str:
        return "Bus"


class Camion(Vehicule):
    """Véhicule de transport de marchandises (la 'capacité' représente ici la charge utile en tonnes)."""

    TARIF_KM = 200  # tarif en FCFA par km

    def __init__(self, immatriculation, marque, modele, vitesse_max=90, capacite=10):
        super().__init__(immatriculation, marque, modele, capacite, vitesse_max)

    def calculer_cout_trajet(self, distance: float) -> float:
        return distance * self.TARIF_KM

    def type_vehicule(self) -> str:
        return "Camion"


# ---------------------------------------------------------------------------
# Fabrique de véhicules (Factory) : permet de recréer le bon type concret de
# Vehicule à partir d'un simple dictionnaire (utilisé lors du rechargement JSON).
# C'est aussi un bon exemple de polymorphisme côté "construction" d'objets.
# ---------------------------------------------------------------------------

TYPES_VEHICULES = {
    "Voiture": Voiture,
    "Moto": Moto,
    "Bus": Bus,
    "Camion": Camion,
}


def creer_vehicule_depuis_dict(d: dict) -> Vehicule:
    """Reconstruit un objet Voiture/Moto/Bus/Camion à partir d'un dictionnaire JSON."""
    classe = TYPES_VEHICULES.get(d["type"])
    if classe is None:
        raise ValueError(f"Type de véhicule inconnu : '{d['type']}'")

    vehicule = classe(
        immatriculation=d["immatriculation"],
        marque=d["marque"],
        modele=d["modele"],
        vitesse_max=d["vitesse_max"],
        capacite=d["capacite"],
    )
    vehicule.etat = d["etat"]  # restaure l'état exact sauvegardé (passe par le setter, donc validé)
    return vehicule
