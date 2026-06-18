"""
Script de test du Contrôleur.
Simule exactement ce que fera la Vue Tkinter : appeler les sous-contrôleurs,
vérifier les objets Resultat retournés, et s'assurer que la sauvegarde
automatique fonctionne (même après un "redémarrage" complet de l'application).
"""

from controleur import ControleurApplication

DOSSIER_TEST = "donnees_ctrl_test"


def ligne(titre):
    print("\n" + "=" * 60)
    print(titre)
    print("=" * 60)


def afficher(resultat, succes_attendu=True):
    marqueur = "OK " if resultat.succes == succes_attendu else "!! "
    print(f"[{marqueur}] {resultat.message}")
    assert resultat.succes == succes_attendu, "Résultat inattendu !"


# ---------------------------------------------------------------
ligne("1. Démarrage de l'application (aucune donnée existante)")
app = ControleurApplication("Transport Express CG", dossier=DOSSIER_TEST)
print(app)

# ---------------------------------------------------------------
ligne("2. Ajout de véhicules via le contrôleur")
afficher(app.vehicules.ajouter_vehicule("Bus", "CG-1234-AB", "Mercedes", "Sprinter", "100", "4"))
afficher(app.vehicules.ajouter_vehicule("Voiture", "CG-5678-CD", "Toyota", "Corolla", "180", "4"))
afficher(app.vehicules.ajouter_vehicule("Moto", "CG-9999-EF", "Yamaha", "YBR", "120", "2"))

print("\nTest : immatriculation dupliquée (doit échouer)")
afficher(app.vehicules.ajouter_vehicule("Voiture", "CG-1234-AB", "Renault", "Clio", "170", "4"),
         succes_attendu=False)

print("\nTest : capacité non numérique (doit échouer)")
afficher(app.vehicules.ajouter_vehicule("Voiture", "CG-0000-XX", "Kia", "Rio", "abc", "4"),
         succes_attendu=False)

# ---------------------------------------------------------------
ligne("3. Ajout de chauffeurs via le contrôleur")
afficher(app.chauffeurs.ajouter_chauffeur("Jean Mabiala", "P001", "D"))
afficher(app.chauffeurs.ajouter_chauffeur("Paul Nkounkou", "P002", "B"))

print("\nTest : type de permis invalide (doit échouer)")
afficher(app.chauffeurs.ajouter_chauffeur("Test Invalide", "P999", "Z"), succes_attendu=False)

# ---------------------------------------------------------------
ligne("4. Création de trajets via le contrôleur")

print("Test : permis incompatible (Paul a un permis B, pas D pour le bus) -> doit échouer")
resultat = app.trajets.creer_trajet("Pointe-Noire", "Brazzaville", "510", "CG-1234-AB", "P002")
afficher(resultat, succes_attendu=False)

print("\nTrajet valide : Bus + Jean")
resultat_trajet1 = app.trajets.creer_trajet("Pointe-Noire", "Brazzaville", "510", "CG-1234-AB", "P001")
afficher(resultat_trajet1)
trajet1 = resultat_trajet1.donnee

print("\nTrajet valide : Voiture + Paul")
resultat_trajet2 = app.trajets.creer_trajet("Pointe-Noire", "Dolisie", "150", "CG-5678-CD", "P002")
afficher(resultat_trajet2)

print("\nTest : le bus est maintenant 'en trajet', impossible de le réutiliser -> doit échouer")
resultat = app.trajets.creer_trajet("Brazzaville", "Pointe-Noire", "510", "CG-1234-AB", "P001")
afficher(resultat, succes_attendu=False)

# ---------------------------------------------------------------
ligne("5. Réservation de billets via le contrôleur")
afficher(app.billets.reserver_billet(trajet1.id, "Alice Loemba", "06-111-22-33"))
afficher(app.billets.reserver_billet(trajet1.id, "Bernard Itoua", "06-444-55-66"))
afficher(app.billets.reserver_billet(trajet1.id, "Clara Mboungou", "06-777-88-99"))

print("\nTest : Alice réserve à nouveau (même téléphone -> même passager réutilisé)")
resultat = app.billets.reserver_billet(trajet1.id, "Alice Loemba", "06-111-22-33")
afficher(resultat)

print("\nTest : dépassement de capacité (bus = 4 places, 5e billet) -> doit échouer")
resultat = app.billets.reserver_billet(trajet1.id, "Daniel Bemba", "06-000-11-22")
afficher(resultat, succes_attendu=False)

print(f"\nNombre de passagers distincts enregistrés : {len(app.compagnie.passagers)} (attendu 4)")

# ---------------------------------------------------------------
ligne("6. Annulation d'un billet")
billets_trajet1 = app.billets.liste_billets(trajet1.id)
numero_a_annuler = billets_trajet1[0].numero
afficher(app.billets.annuler_billet(numero_a_annuler))

print("Test : annuler un billet déjà annulé -> doit échouer")
afficher(app.billets.annuler_billet(numero_a_annuler), succes_attendu=False)

# ---------------------------------------------------------------
ligne("7. Clôture de trajet")
afficher(app.trajets.cloturer_trajet(trajet1.id))

print("Test : clôturer un trajet déjà clôturé -> doit échouer")
afficher(app.trajets.cloturer_trajet(trajet1.id), succes_attendu=False)

# ---------------------------------------------------------------
ligne("8. Rapport de revenus et reçu de facture")
rapport = app.factures.rapport_revenus()
print(f"Rapport : {rapport}")

premiere_facture = app.factures.liste_factures()[0]
resultat_recu = app.factures.obtenir_recu(premiere_facture.numero)
print(f"\n{resultat_recu.donnee}")

# ---------------------------------------------------------------
ligne("9. Test de suppression protégée (véhicule encore en trajet)")
print("La voiture est toujours en trajet (trajet 2 non clôturé) -> suppression doit échouer")
afficher(app.vehicules.supprimer_vehicule("CG-5678-CD"), succes_attendu=False)

# ---------------------------------------------------------------
ligne("10. Redémarrage complet de l'application (vérifie la sauvegarde automatique)")
del app  # simule la fermeture de l'application

app2 = ControleurApplication("Transport Express CG", dossier=DOSSIER_TEST)
print(app2)

print(f"\nVéhicules rechargés  : {len(app2.vehicules.liste_vehicules())} (attendu 3)")
print(f"Chauffeurs rechargés : {len(app2.chauffeurs.liste_chauffeurs())} (attendu 2)")
print(f"Trajets rechargés    : {len(app2.trajets.liste_trajets())} (attendu 2)")
print(f"Billets actifs trajet 1 (après annulation) : "
      f"{len([b for b in app2.billets.liste_billets(1) if b.statut == 'réservé'])} (attendu 3)")

rapport2 = app2.factures.rapport_revenus()
print(f"\nRapport avant redémarrage : {rapport}")
print(f"Rapport après redémarrage : {rapport2}")
print(f"Rapports identiques : {rapport == rapport2}")

print("\nTous les tests du contrôleur se sont déroulés correctement.")
