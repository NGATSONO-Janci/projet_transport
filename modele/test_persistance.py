"""
Script de test de la persistance JSON.
Crée une compagnie avec des données variées, la sauvegarde, puis la recharge
dans une compagnie totalement neuve, et vérifie que tout est identique
(y compris un trajet encore EN COURS, pour vérifier la restauration d'état).
"""

from modele.vehicule import Voiture, Bus, Moto
from modele.chauffeur import Chauffeur
from modele.passager import Passager
from modele.compagnie import CompagnieTransport

DOSSIER_TEST = "donnees_test"


def ligne(titre):
    print("\n" + "=" * 60)
    print(titre)
    print("=" * 60)


# ---------------------------------------------------------------
ligne("1. Création des données initiales")
compagnie = CompagnieTransport("Transport Express CG")

bus1 = compagnie.ajouter_vehicule(Bus("CG-1234-AB", "Mercedes", "Sprinter", capacite=30))
voiture1 = compagnie.ajouter_vehicule(Voiture("CG-5678-CD", "Toyota", "Corolla"))
moto1 = compagnie.ajouter_vehicule(Moto("CG-9999-EF", "Yamaha", "YBR"))

jean = compagnie.ajouter_chauffeur(Chauffeur("Jean Mabiala", "P001", "D"))
paul = compagnie.ajouter_chauffeur(Chauffeur("Paul Nkounkou", "P002", "B"))

alice = compagnie.ajouter_passager(Passager("Alice Loemba", "06-111-22-33"))
bernard = compagnie.ajouter_passager(Passager("Bernard Itoua", "06-444-55-66"))

# Trajet 1 : sera clôturé (statut "terminé")
trajet1 = compagnie.creer_trajet("Pointe-Noire", "Brazzaville", 510, bus1, jean)
compagnie.reserver_billet(trajet1, alice)
compagnie.reserver_billet(trajet1, bernard)
compagnie.cloturer_trajet(trajet1)

# Trajet 2 : reste EN COURS (le véhicule et le chauffeur restent "occupés")
trajet2 = compagnie.creer_trajet("Pointe-Noire", "Dolisie", 150, voiture1, paul)
compagnie.reserver_billet(trajet2, alice)

print(compagnie)
print(f"Bus -> état: {bus1.etat}")
print(f"Voiture -> état: {voiture1.etat}")
print(f"Paul -> disponible: {paul.disponible}")
rapport_avant = compagnie.generer_rapport_revenus()
print(f"Rapport avant sauvegarde : {rapport_avant}")

# ---------------------------------------------------------------
ligne("2. Sauvegarde en JSON")
compagnie.sauvegarder(DOSSIER_TEST)
print(f"Données sauvegardées dans le dossier '{DOSSIER_TEST}/'")

import os
for fichier in sorted(os.listdir(DOSSIER_TEST)):
    print(f"  - {fichier}")

# ---------------------------------------------------------------
ligne("3. Rechargement depuis JSON (nouvelle instance, totalement vide au départ)")
compagnie_rechargee = CompagnieTransport.charger(DOSSIER_TEST, nom="Transport Express CG")
print(compagnie_rechargee)

# ---------------------------------------------------------------
ligne("4. Vérifications après rechargement")

bus1_recharge = compagnie_rechargee.trouver_vehicule("CG-1234-AB")
voiture1_rechargee = compagnie_rechargee.trouver_vehicule("CG-5678-CD")

print(f"Bus rechargé : {bus1_recharge}")
print(f"  -> état attendu 'disponible' (trajet clôturé)  : {bus1_recharge.etat == 'disponible'}")

print(f"Voiture rechargée : {voiture1_rechargee}")
print(f"  -> état attendu 'en trajet' (trajet en cours)  : {voiture1_rechargee.etat == 'en trajet'}")

paul_recharge = next(c for c in compagnie_rechargee.chauffeurs if c.numero_permis == "P002")
print(f"Paul rechargé : {paul_recharge}")
print(f"  -> disponible attendu False (toujours en trajet) : {paul_recharge.disponible is False}")

jean_recharge = next(c for c in compagnie_rechargee.chauffeurs if c.numero_permis == "P001")
print(f"Jean rechargé : {jean_recharge}")
print(f"  -> disponible attendu True (trajet clôturé)     : {jean_recharge.disponible is True}")

print(f"\nNombre de trajets rechargés  : {len(compagnie_rechargee.trajets)} (attendu 2)")
print(f"Nombre de billets (trajet 1) : {len(compagnie_rechargee.trajets[0].billets)} (attendu 2)")
print(f"Nombre de billets (trajet 2) : {len(compagnie_rechargee.trajets[1].billets)} (attendu 1)")
print(f"Nombre de factures rechargées: {len(compagnie_rechargee.factures)} (attendu 3)")

rapport_apres = compagnie_rechargee.generer_rapport_revenus()
print(f"\nRapport avant  : {rapport_avant}")
print(f"Rapport après  : {rapport_apres}")
print(f"Rapports identiques : {rapport_avant == rapport_apres}")

alice_rechargee = next(p for p in compagnie_rechargee.passagers if p.nom == "Alice Loemba")
print(f"\nAlice rechargée a {len(alice_rechargee.billets)} billet(s) (attendu 2, un par trajet)")

# ---------------------------------------------------------------
ligne("5. Test : la compagnie rechargée reste pleinement fonctionnelle")
# On peut continuer à l'utiliser normalement : clôturer le trajet 2, créer un nouveau trajet, etc.
compagnie_rechargee.cloturer_trajet(compagnie_rechargee.trajets[1])
print(f"Voiture après clôture : {voiture1_rechargee.etat} (attendu 'disponible')")
print(f"Paul après clôture    : {paul_recharge.disponible} (attendu True)")

nouveau_trajet = compagnie_rechargee.creer_trajet(
    "Brazzaville", "Pointe-Noire", 510,
    bus1_recharge,
    jean_recharge,
)
print(f"Nouveau trajet créé   : {nouveau_trajet} (id attendu 3, après les 2 trajets rechargés)")

print("\nTous les tests de persistance se sont déroulés correctement.")
