"""
6-verification.py
-----------------
Vérification des propriétés d'un graphe d'ordonnancement :
  - un seul point d'entrée (α) ;
  - un seul point de sortie (ω) ;
  - pas de circuit (méthode d'élimination des points d'entrée) ;
  - pas d'arc à valeur négative.

La méthode d'élimination des points d'entrée sert AUSSI à calculer les
rangs : les sommets éliminés à l'itération k sont exactement les sommets
de rang k (algorithme du cours "Rang d'un sommet" : ensembles S0, S1, ...).
"""

import importlib

affichage = importlib.import_module("6-affichage")
graphe = importlib.import_module("6-graphe")
afficher = affichage.afficher


def trouver_points_entree(matrice):
    """Points d'entrée = sommets sans prédécesseur (colonne vide dans la matrice)."""
    points = []
    for sommet in range(len(matrice)):
        if len(graphe.predecesseurs_sommet(matrice, sommet)) == 0:
            points.append(sommet)
    return points


def trouver_points_sortie(matrice):
    """Points de sortie = sommets sans successeur (ligne vide dans la matrice)."""
    points = []
    for sommet in range(len(matrice)):
        if len(graphe.successeurs(matrice, sommet)) == 0:
            points.append(sommet)
    return points


def eliminer_points_entree(matrice):
    """
    Détection de circuit par élimination successive des points d'entrée,
    avec calcul des rangs en même temps.

    Principe (cours) :
      - on compte pour chaque sommet son nombre de prédécesseurs d°-(s) ;
      - à l'itération k, les points d'entrée sont les sommets restants
        dont d°-(s) = 0 : ils reçoivent le rang k ;
      - on les supprime : chacun de leurs successeurs perd 1 prédécesseur ;
      - si à un moment il reste des sommets mais aucun point d'entrée,
        le graphe contient un circuit.

    Renvoie la liste rangs[s] si le graphe est sans circuit, None sinon.
    """
    nombre_sommets = len(matrice)

    # d°-(s) : nombre de prédécesseurs de chaque sommet
    nombre_predecesseurs = []
    for sommet in range(nombre_sommets):
        nombre_predecesseurs.append(len(graphe.predecesseurs_sommet(matrice, sommet)))

    sommets_restants = []
    for sommet in range(nombre_sommets):
        sommets_restants.append(sommet)

    rangs = []
    for sommet in range(nombre_sommets):
        rangs.append(None)

    afficher("* Détection de circuit")
    afficher("* Méthode d'élimination des points d'entrée")

    k = 0
    while len(sommets_restants) > 0:
        # Points d'entrée du graphe restant
        points_entree = []
        for sommet in sommets_restants:
            if nombre_predecesseurs[sommet] == 0:
                points_entree.append(sommet)

        # Plus aucun point d'entrée alors qu'il reste des sommets : circuit
        if len(points_entree) == 0:
            afficher("Points d'entrée : Aucun")
            afficher("-> Il y a au moins un circuit : les sommets "
                     + affichage.liste_en_texte(sommets_restants)
                     + " ne peuvent pas être éliminés")
            return None

        afficher("Points d'entrée : " + affichage.liste_en_texte(points_entree)
                 + "   (itération " + str(k) + ")")
        afficher("Suppression des points d'entrée")

        # Suppression : rang k, et mise à jour des d°- des successeurs
        for sommet in points_entree:
            rangs[sommet] = k
            sommets_restants.remove(sommet)
            for successeur in graphe.successeurs(matrice, sommet):
                nombre_predecesseurs[successeur] = nombre_predecesseurs[successeur] - 1

        afficher("Sommets restants : " + affichage.liste_en_texte(sommets_restants))
        k = k + 1

    afficher("-> Il n'y a pas de circuit")
    return rangs


def trouver_arcs_negatifs(matrice):
    """Renvoie la liste des arcs (i, j, valeur) dont la valeur est strictement négative."""
    arcs_negatifs = []
    for arc in graphe.liste_des_arcs(matrice):
        if arc[2] < 0:
            arcs_negatifs.append(arc)
    return arcs_negatifs


def verifier_graphe_ordonnancement(matrice):
    """
    Vérifie les 4 propriétés d'un graphe d'ordonnancement et affiche la trace.
    Renvoie la liste des rangs si toutes les propriétés sont vérifiées,
    None sinon (le programme principal revient alors au menu).
    """
    proprietes_fausses = []

    # 1) Un seul point d'entrée
    entrees = trouver_points_entree(matrice)
    if len(entrees) == 1:
        afficher("Il y a un seul point d'entrée, " + str(entrees[0]))
    else:
        afficher("Il y a " + str(len(entrees)) + " points d'entrée : "
                 + affichage.liste_en_texte(entrees))
        proprietes_fausses.append("un seul point d'entrée")

    # 2) Un seul point de sortie
    sorties = trouver_points_sortie(matrice)
    if len(sorties) == 1:
        afficher("Il y a un seul point de sortie, " + str(sorties[0]))
    else:
        afficher("Il y a " + str(len(sorties)) + " points de sortie : "
                 + affichage.liste_en_texte(sorties))
        proprietes_fausses.append("un seul point de sortie")

    # 3) Pas de circuit (et calcul des rangs au passage)
    rangs = eliminer_points_entree(matrice)
    if rangs is None:
        proprietes_fausses.append("pas de circuit")

    # 4) Pas d'arc à valeur négative
    arcs_negatifs = trouver_arcs_negatifs(matrice)
    if len(arcs_negatifs) == 0:
        afficher("Il n'y a pas d'arcs négatifs")
    else:
        afficher("Il y a " + str(len(arcs_negatifs)) + " arc(s) à valeur négative :")
        for arc in arcs_negatifs:
            afficher("   " + str(arc[0]) + " -> " + str(arc[1]) + " = " + str(arc[2]))
        proprietes_fausses.append("pas d'arc négatif")

    # Conclusion
    if len(proprietes_fausses) == 0:
        afficher("-> C'est un graphe d'ordonnancement")
        return rangs

    afficher("-> Ce n'est PAS un graphe d'ordonnancement.")
    afficher("   Propriété(s) non vérifiée(s) : " + ", ".join(proprietes_fausses))
    return None
