"""
Script de test du modèle (couche M du MVC).
Permet de vérifier que toutes les classes fonctionnent ensemble correctement,
avant de construire la Vue (Tkinter) et le Contrôleur.
"""

from modele.vehicule import Voiture, Moto, Bus, Camion, Vehicule
from modele.chauffeur import Chauffeur
from modele.passager import Passager
from modele.compagnie import CompagnieTransport
from modele.exceptions import (
    CapaciteDepasseeException,
    PermisIncompatibleException,
    VehiculeIndisponibleException,
)


def ligne(titre):
    print("\n" + "=" * 60)
    print(titre)
    print("=" * 60)


# ---------------------------------------------------------------
ligne("1. Création de la compagnie et des véhicules")
compagnie = CompagnieTransport("Transport Express CG")

bus1 = compagnie.ajouter_vehicule(Bus("CG-1234-AB", "Mercedes", "Sprinter", capacite=4))
voiture1 = compagnie.ajouter_vehicule(Voiture("CG-5678-CD", "Toyota", "Corolla"))
moto1 = compagnie.ajouter_vehicule(Moto("CG-9999-EF", "Yamaha", "YBR"))
camion1 = compagnie.ajouter_vehicule(Camion("CG-1111-GH", "Volvo", "FH16"))

for v in compagnie.vehicules:
    print(v)  # utilise __str__ -> afficher_info()

print(f"\nNombre total de véhicules créés (méthode de classe) : {Vehicule.compter_total()}")

# ---------------------------------------------------------------
ligne("2. Polymorphisme : calcul du coût pour 100 km, selon le type de véhicule")
distance = 100
for v in compagnie.vehicules:
    cout = v.calculer_cout_trajet(distance)
    print(f"{v.type_vehicule():10s} -> {cout:>8.0f} FCFA pour {distance} km")

# ---------------------------------------------------------------
ligne("3. Ajout de chauffeurs")
jean = compagnie.ajouter_chauffeur(Chauffeur("Jean Mabiala", "P001", "D"))   # permis Bus
paul = compagnie.ajouter_chauffeur(Chauffeur("Paul Nkounkou", "P002", "B"))  # permis Voiture

for c in compagnie.chauffeurs:
    print(c)

# ---------------------------------------------------------------
ligne("4. Test d'incompatibilité de permis (gestion d'exception)")
try:
    compagnie.creer_trajet("Pointe-Noire", "Brazzaville", 510, bus1, paul)  # Paul n'a pas le permis D
except PermisIncompatibleException as e:
    print(f"Exception capturée comme attendu : {e}")

# ---------------------------------------------------------------
ligne("5. Création d'un trajet valide")
trajet1 = compagnie.creer_trajet("Pointe-Noire", "Brazzaville", 510, bus1, jean)
print(trajet1)
print(f"État du bus après affectation : {bus1.etat}")
print(f"Disponibilité de Jean après affectation : {jean.disponible}")

# ---------------------------------------------------------------
ligne("6. Réservation de billets pour des passagers")
alice = compagnie.ajouter_passager(Passager("Alice Loemba", "06-111-22-33"))
bernard = compagnie.ajouter_passager(Passager("Bernard Itoua", "06-444-55-66"))

billet1 = compagnie.reserver_billet(trajet1, alice)
billet2 = compagnie.reserver_billet(trajet1, bernard)
print(billet1)
print(billet2)

# ---------------------------------------------------------------
ligne("7. Test de dépassement de capacité (le bus a une capacité de 4)")
try:
    clara = compagnie.ajouter_passager(Passager("Clara Mboungou", "06-777-88-99"))
    daniel = compagnie.ajouter_passager(Passager("Daniel Bemba", "06-000-11-22"))
    eric = compagnie.ajouter_passager(Passager("Eric Samba", "06-333-44-55"))
    compagnie.reserver_billet(trajet1, clara)
    compagnie.reserver_billet(trajet1, daniel)
    compagnie.reserver_billet(trajet1, eric)  # 5e passager -> dépasse la capacité de 4
except CapaciteDepasseeException as e:
    print(f"Exception capturée comme attendu : {e}")

# ---------------------------------------------------------------
ligne("8. Clôture du trajet")
compagnie.cloturer_trajet(trajet1)
print(trajet1)
print(f"État du bus après clôture : {bus1.etat}")
print(f"Disponibilité de Jean après clôture : {jean.disponible}")

# ---------------------------------------------------------------
ligne("9. Rapport de revenus")
rapport = compagnie.generer_rapport_revenus()
print(rapport)

# ---------------------------------------------------------------
ligne("10. Reçu de facture")
print(compagnie.factures[0].generer_recu())

# ---------------------------------------------------------------
ligne("11. Test : impossible d'instancier la classe abstraite Vehicule")
try:
    Vehicule("X", "Y", "Z", 4, 100)
except TypeError as e:
    print(f"Exception capturée comme attendu : {e}")

print("\nTous les tests se sont déroulés correctement.")
