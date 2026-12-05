"""
6-graphe.py
-----------
Construction du graphe d'ordonnancement et affichage de sa matrice des valeurs.

Sommets : 0 = α (début fictif), 1..N = les tâches, N+1 = ω (fin fictive).
Le graphe est stocké sous forme de MATRICE DES VALEURS :
    matrice[i][j] = valeur de l'arc i -> j
    matrice[i][j] = None s'il n'y a pas d'arc (affiché '*')
"""

import importlib

affichage = importlib.import_module("6-affichage")
afficher = affichage.afficher


def construire_matrice_valeurs(durees, predecesseurs):
    """
    Construit la matrice des valeurs du graphe d'ordonnancement (méthode
    potentiel-tâches vue en cours) :
      - α -> chaque tâche sans prédécesseur, valeur 0 ;
      - pour chaque contrainte "i est prédécesseur de j" : arc i -> j de
        valeur = durée de i ;
      - chaque tâche qui n'est prédécesseur d'aucune autre -> ω, valeur =
        sa durée.
    """
    nombre_taches = len(durees)
    nombre_sommets = nombre_taches + 2
    alpha = 0
    omega = nombre_taches + 1

    # Matrice carrée remplie de None (= pas d'arc)
    matrice = []
    for i in range(nombre_sommets):
        ligne = []
        for j in range(nombre_sommets):
            ligne.append(None)
        matrice.append(ligne)

    # 1) Arcs α -> tâches sans prédécesseur (valeur 0)
    for tache in range(1, nombre_taches + 1):
        if len(predecesseurs[tache]) == 0:
            matrice[alpha][tache] = 0

    # 2) Arcs des contraintes : prédécesseur -> tâche (valeur = durée du prédécesseur)
    for tache in range(1, nombre_taches + 1):
        for predecesseur in predecesseurs[tache]:
            matrice[predecesseur][tache] = durees[predecesseur]

    # 3) Arcs tâches "finales" -> ω (valeur = durée de la tâche)
    #    Une tâche est finale si elle n'apparaît comme prédécesseur d'aucune tâche.
    est_un_predecesseur = []
    for sommet in range(nombre_sommets):
        est_un_predecesseur.append(False)
    for tache in range(1, nombre_taches + 1):
        for predecesseur in predecesseurs[tache]:
            est_un_predecesseur[predecesseur] = True

    for tache in range(1, nombre_taches + 1):
        if not est_un_predecesseur[tache]:
            matrice[tache][omega] = durees[tache]

    return matrice


def durees_des_sommets(durees):
    """
    Renvoie une liste duree_sommet[s] pour tous les sommets 0..N+1 :
    les tâches fictives α et ω ont une durée nulle.
    """
    nombre_taches = len(durees)
    duree_sommet = [0]
    for tache in range(1, nombre_taches + 1):
        duree_sommet.append(durees[tache])
    duree_sommet.append(0)
    return duree_sommet


def successeurs(matrice, sommet):
    """Liste des successeurs d'un sommet (cases non vides de sa LIGNE)."""
    liste = []
    for j in range(len(matrice)):
        if matrice[sommet][j] is not None:
            liste.append(j)
    return liste


def predecesseurs_sommet(matrice, sommet):
    """Liste des prédécesseurs d'un sommet (cases non vides de sa COLONNE)."""
    liste = []
    for i in range(len(matrice)):
        if matrice[i][sommet] is not None:
            liste.append(i)
    return liste


def liste_des_arcs(matrice):
    """Renvoie la liste des arcs sous forme de triplets (origine, extrémité, valeur)."""
    arcs = []
    for i in range(len(matrice)):
        for j in range(len(matrice)):
            if matrice[i][j] is not None:
                arcs.append((i, j, matrice[i][j]))
    return arcs


def afficher_arcs(matrice):
    """Affiche le graphe comme un jeu de triplets 'i -> j = valeur'."""
    arcs = liste_des_arcs(matrice)
    afficher("* Création du graphe d'ordonnancement :")
    afficher(str(len(matrice)) + " sommets (0 = alpha, " + str(len(matrice) - 1) + " = omega)")
    afficher(str(len(arcs)) + " arcs")
    for arc in arcs:
        afficher(str(arc[0]) + " -> " + str(arc[1]) + " = " + str(arc[2]))


def afficher_matrice(matrice):
    """
    Affiche la matrice des valeurs avec les en-têtes de lignes et de
    colonnes. Toutes les colonnes ont la même largeur (celle du plus long
    texte : numéro de sommet ou valeur), ce qui garde l'alignement même
    avec des nombres à plusieurs chiffres. '*' = pas d'arc.
    """
    nombre_sommets = len(matrice)

    # 1) Largeur commune à toutes les colonnes
    largeur = len(str(nombre_sommets - 1))
    for i in range(nombre_sommets):
        for j in range(nombre_sommets):
            if matrice[i][j] is not None:
                if len(str(matrice[i][j])) > largeur:
                    largeur = len(str(matrice[i][j]))

    # 2) Ligne d'en-tête : numéros des colonnes
    entete = " " * largeur
    for j in range(nombre_sommets):
        entete = entete + " " + str(j).rjust(largeur)
    afficher("* Matrice des valeurs :")
    afficher(entete)

    # 3) Une ligne par sommet : numéro de la ligne puis les valeurs
    for i in range(nombre_sommets):
        texte_ligne = str(i).rjust(largeur)
        for j in range(nombre_sommets):
            if matrice[i][j] is None:
                case = "*"
            else:
                case = str(matrice[i][j])
            texte_ligne = texte_ligne + " " + case.rjust(largeur)
        afficher(texte_ligne)
