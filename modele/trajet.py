"""
Module trajet.py

Définit la classe Trajet, qui représente un déplacement effectué par un véhicule
et un chauffeur entre deux villes. Démontre la composition : un Trajet "possède"
un Vehicule, un Chauffeur et une liste de Billets.
"""

from datetime import date
from .exceptions import VehiculeIndisponibleException, ChauffeurIndisponibleException


class Trajet:
    """Représente un trajet entre deux villes, assuré par un véhicule et un chauffeur."""

    _compteur_id = 0  # attribut de classe : génère des identifiants uniques

    def __init__(self, ville_depart: str, ville_arrivee: str, distance: float,
                 vehicule, chauffeur, date_trajet: date = None):
        if distance <= 0:
            raise ValueError("La distance doit être strictement positive.")
        if vehicule.etat != "disponible":
            raise VehiculeIndisponibleException(
                f"Le véhicule {vehicule.immatriculation} n'est pas disponible (état: {vehicule.etat})."
            )
        if not chauffeur.disponible:
            raise ChauffeurIndisponibleException(f"Le chauffeur {chauffeur.nom} n'est pas disponible.")

        # Affecte le chauffeur (vérifie aussi la compatibilité du permis -> peut lever PermisIncompatibleException)
        chauffeur.affecter_vehicule(vehicule)
        vehicule.etat = "en trajet"

        Trajet._compteur_id += 1
        self._id = Trajet._compteur_id
        self._ville_depart = ville_depart
        self._ville_arrivee = ville_arrivee
        self._distance = distance
        self._vehicule = vehicule
        self._chauffeur = chauffeur
        self._date = date_trajet or date.today()
        self._statut = "en cours"  # en cours | terminé
        self._billets = []  # composition : billets vendus pour ce trajet

    # ---------------- Propriétés ----------------

    @property
    def id(self):
        return self._id

    @property
    def ville_depart(self):
        return self._ville_depart

    @property
    def ville_arrivee(self):
        return self._ville_arrivee

    @property
    def distance(self):
        return self._distance

    @property
    def vehicule(self):
        return self._vehicule

    @property
    def chauffeur(self):
        return self._chauffeur

    @property
    def statut(self):
        return self._statut

    @property
    def billets(self):
        return list(self._billets)

    # ---------------- Logique métier ----------------

    def ajouter_billet(self, billet):
        """Ajoute un billet au trajet, en vérifiant la capacité restante du véhicule."""
        places_deja_vendues = len([b for b in self._billets if b.statut == "réservé"])
        self._vehicule.verifier_capacite(places_deja_vendues + 1)
        self._billets.append(billet)

    def cloturer(self):
        """Termine le trajet : libère le véhicule et le chauffeur pour de nouvelles affectations."""
        self._statut = "terminé"
        self._vehicule.etat = "disponible"
        self._chauffeur.liberer()

    def calculer_revenu_total(self) -> float:
        """Somme des prix de tous les billets encore valides (non annulés) de ce trajet."""
        return sum(b.prix for b in self._billets if b.statut == "réservé")

    def to_dict(self) -> dict:
        return {
            "id": self._id,
            "ville_depart": self._ville_depart,
            "ville_arrivee": self._ville_arrivee,
            "distance": self._distance,
            "immatriculation_vehicule": self._vehicule.immatriculation,
            "numero_permis_chauffeur": self._chauffeur.numero_permis,
            "chauffeur_nom": self._chauffeur.nom,
            "date": self._date.isoformat(),
            "statut": self._statut,
        }

    @classmethod
    def depuis_dict(cls, d: dict, vehicule, chauffeur) -> "Trajet":
        """
        Reconstruit un Trajet à partir d'un dictionnaire JSON, SANS repasser
        par les vérifications métier du constructeur (le trajet a déjà été
        validé lors de sa création initiale, et le véhicule/chauffeur ont déjà
        leur état correctement restauré par CompagnieTransport.charger()).
        """
        trajet = cls.__new__(cls)  # crée l'instance sans appeler __init__
        trajet._id = d["id"]
        trajet._ville_depart = d["ville_depart"]
        trajet._ville_arrivee = d["ville_arrivee"]
        trajet._distance = d["distance"]
        trajet._vehicule = vehicule
        trajet._chauffeur = chauffeur
        trajet._date = date.fromisoformat(d["date"])
        trajet._statut = d["statut"]
        trajet._billets = []

        if d["id"] > cls._compteur_id:
            cls._compteur_id = d["id"]  # évite les collisions d'id pour les futurs trajets

        return trajet

    def _restaurer_billet(self, billet):
        """
        Ajoute un billet déjà existant à la liste interne, sans revalider la
        capacité du véhicule (utilisé uniquement par CompagnieTransport.charger(),
        car ce billet a déjà été validé lors de sa création initiale).
        """
        self._billets.append(billet)

    def __str__(self):
        return (f"Trajet #{self._id}: {self._ville_depart} -> {self._ville_arrivee} "
                f"({self._distance} km) - {self._vehicule.type_vehicule()} {self._vehicule.immatriculation} "
                f"- Chauffeur: {self._chauffeur.nom} - Statut: {self._statut}")
