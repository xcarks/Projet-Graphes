"""
6-calendriers.py
----------------
Calculs d'ordonnancement (méthode MPM du cours) sur un graphe valide :
  - ordre des sommets par rangs croissants (tri topologique) ;
  - calendrier au plus tôt et durée totale du projet ;
  - calendrier au plus tard (date au plus tard de ω = date au plus tôt de ω) ;
  - marges totales et marges libres ;
  - chemin(s) critique(s).

Rappel : la valeur de l'arc i -> j est la durée de i. La date d'un sommet
est sa date de DÉBUT (au plus tôt ou au plus tard).
"""

import importlib

affichage = importlib.import_module("6-affichage")
graphe = importlib.import_module("6-graphe")
afficher = affichage.afficher


def ordre_par_rangs_croissants(rangs):
    """
    Tri topologique : renvoie la liste des sommets rangée par rang croissant
    (d'abord tous les sommets de rang 0, puis ceux de rang 1, etc.).
    """
    rang_maximum = 0
    for rang in rangs:
        if rang > rang_maximum:
            rang_maximum = rang

    ordre = []
    for rang in range(rang_maximum + 1):
        for sommet in range(len(rangs)):
            if rangs[sommet] == rang:
                ordre.append(sommet)
    return ordre


def afficher_rangs(rangs):
    """Affiche, pour chaque rang, la liste des sommets qui ont ce rang, puis le rang de chaque sommet."""
    ordre = ordre_par_rangs_croissants(rangs)
    rang_maximum = rangs[ordre[-1]]

    afficher("Le rang d'un sommet est le numéro de l'itération à laquelle il a été")
    afficher("éliminé dans la méthode d'élimination des points d'entrée (étape 3).")
    afficher()
    lignes = []
    for rang in range(rang_maximum + 1):
        sommets_du_rang = []
        for sommet in range(len(rangs)):
            if rangs[sommet] == rang:
                sommets_du_rang.append(sommet)
        lignes.append([str(rang), affichage.liste_en_texte(sommets_du_rang)])
    affichage.afficher_tableau(["Rang", "Sommets"], lignes)

    afficher()
    lignes = []
    for sommet in range(len(rangs)):
        lignes.append([str(sommet), str(rangs[sommet])])
    affichage.afficher_tableau(["Sommet", "Rang"], lignes)

    afficher()
    afficher("Ordre des sommets par rangs croissants : " + affichage.liste_en_texte(ordre))


def calculer_dates_au_plus_tot(matrice, rangs):
    """
    Calendrier au plus tôt (rangs croissants) :
        date_tot(α) = 0
        date_tot(j) = max sur les prédécesseurs i de ( date_tot(i) + valeur(i -> j) )
    Comme on traite les sommets par rang croissant, les dates des
    prédécesseurs sont toujours déjà calculées.
    Affiche le détail des calculs et renvoie la liste date_tot.
    """
    ordre = ordre_par_rangs_croissants(rangs)
    dates_tot = []
    for sommet in range(len(matrice)):
        dates_tot.append(None)

    lignes = []
    for sommet in ordre:
        liste_predecesseurs = graphe.predecesseurs_sommet(matrice, sommet)

        if len(liste_predecesseurs) == 0:
            # Point d'entrée (α) : le projet commence à la date 0
            dates_tot[sommet] = 0
            detail = "-"
        else:
            meilleure_date = None
            morceaux_detail = []
            for predecesseur in liste_predecesseurs:
                candidat = dates_tot[predecesseur] + matrice[predecesseur][sommet]
                morceaux_detail.append(str(dates_tot[predecesseur]) + "+"
                                       + str(matrice[predecesseur][sommet]) + "="
                                       + str(candidat) + " (par " + str(predecesseur) + ")")
                # On garde le MAXIMUM (chemin le plus long depuis α)
                if meilleure_date is None or candidat > meilleure_date:
                    meilleure_date = candidat
            dates_tot[sommet] = meilleure_date
            detail = ", ".join(morceaux_detail)

        lignes.append([str(sommet), str(rangs[sommet]),
                       affichage.liste_en_texte(liste_predecesseurs),
                       detail, str(dates_tot[sommet])])

    affichage.afficher_tableau(["Sommet", "Rang", "Prédécesseurs",
                                "Dates par prédécesseur", "Date au plus tôt"], lignes)
    return dates_tot


def calculer_dates_au_plus_tard(matrice, rangs, dates_tot):
    """
    Calendrier au plus tard (rangs décroissants) :
        date_tard(ω) = date_tot(ω)       (convention de l'énoncé)
        date_tard(i) = min sur les successeurs j de ( date_tard(j) - valeur(i -> j) )
    Comme on traite les sommets par rang décroissant, les dates des
    successeurs sont toujours déjà calculées.
    Affiche le détail des calculs et renvoie la liste date_tard.
    """
    ordre = ordre_par_rangs_croissants(rangs)
    dates_tard = []
    for sommet in range(len(matrice)):
        dates_tard.append(None)

    lignes = []
    # Parcours de l'ordre à l'envers : rangs décroissants
    position = len(ordre) - 1
    while position >= 0:
        sommet = ordre[position]
        liste_successeurs = graphe.successeurs(matrice, sommet)

        if len(liste_successeurs) == 0:
            # Point de sortie (ω) : date au plus tard = date au plus tôt
            dates_tard[sommet] = dates_tot[sommet]
            detail = "-"
        else:
            meilleure_date = None
            morceaux_detail = []
            for successeur in liste_successeurs:
                candidat = dates_tard[successeur] - matrice[sommet][successeur]
                morceaux_detail.append(str(dates_tard[successeur]) + "-"
                                       + str(matrice[sommet][successeur]) + "="
                                       + str(candidat) + " (par " + str(successeur) + ")")
                # On garde le MINIMUM
                if meilleure_date is None or candidat < meilleure_date:
                    meilleure_date = candidat
            dates_tard[sommet] = meilleure_date
            detail = ", ".join(morceaux_detail)

        lignes.append([str(sommet), str(rangs[sommet]),
                       affichage.liste_en_texte(liste_successeurs),
                       detail, str(dates_tard[sommet])])
        position = position - 1

    affichage.afficher_tableau(["Sommet", "Rang", "Successeurs",
                                "Dates par successeur", "Date au plus tard"], lignes)
    return dates_tard


def calculer_marges(matrice, dates_tot, dates_tard):
    """
    Calcule pour chaque sommet :
      - la marge totale  : MT(i) = date_tard(i) - date_tot(i)
        (retard possible sans retarder la fin du projet) ;
      - la marge libre   : ML(i) = min sur les successeurs j de
        ( date_tot(j) - date_tot(i) - valeur(i -> j) )
        (retard possible sans retarder la date au plus tôt d'aucun successeur).
        Pour ω (aucun successeur), la marge libre vaut 0 par convention.
    Renvoie le couple (marges_totales, marges_libres).
    """
    marges_totales = []
    marges_libres = []
    for sommet in range(len(matrice)):
        marges_totales.append(dates_tard[sommet] - dates_tot[sommet])

        liste_successeurs = graphe.successeurs(matrice, sommet)
        if len(liste_successeurs) == 0:
            marges_libres.append(0)
        else:
            plus_petite = None
            for successeur in liste_successeurs:
                ecart = dates_tot[successeur] - dates_tot[sommet] - matrice[sommet][successeur]
                if plus_petite is None or ecart < plus_petite:
                    plus_petite = ecart
            marges_libres.append(plus_petite)
    return marges_totales, marges_libres


def afficher_marges(dates_tot, dates_tard, marges_totales, marges_libres):
    """Affiche le tableau des marges avec le détail des calculs."""
    lignes = []
    for sommet in range(len(dates_tot)):
        lignes.append([str(sommet), str(dates_tot[sommet]), str(dates_tard[sommet]),
                       str(dates_tard[sommet]) + "-" + str(dates_tot[sommet]) + "="
                       + str(marges_totales[sommet]),
                       str(marges_libres[sommet])])
    affichage.afficher_tableau(["Sommet", "Date au plus tôt", "Date au plus tard",
                                "Marge totale", "Marge libre"], lignes)


def trouver_chemins_critiques(matrice, dates_tot, marges_totales):
    """
    Recherche de TOUS les chemins critiques de α (0) à ω (dernier sommet).

    Un arc i -> j est "critique" si j est une tâche critique (marge totale
    nulle) et si date_tot(i) + valeur(i -> j) = date_tot(j) : cet arc fait
    partie d'un plus long chemin. Un chemin critique est un chemin de α à ω
    qui n'utilise que des arcs critiques ; sa longueur est donc égale à la
    durée totale du projet.

    Parcours en profondeur avec une pile de chemins partiels : on part du
    chemin [α] et on prolonge chaque chemin par tous ses arcs critiques,
    jusqu'à arriver à ω.
    """
    alpha = 0
    omega = len(matrice) - 1
    chemins_trouves = []

    pile = [[alpha]]
    while len(pile) > 0:
        chemin = pile.pop()
        dernier_sommet = chemin[-1]

        if dernier_sommet == omega:
            chemins_trouves.append(chemin)
            continue

        for successeur in graphe.successeurs(matrice, dernier_sommet):
            arc_critique = (marges_totales[successeur] == 0
                            and dates_tot[dernier_sommet] + matrice[dernier_sommet][successeur]
                            == dates_tot[successeur])
            if arc_critique:
                nouveau_chemin = chemin + [successeur]   # copie prolongée du chemin
                pile.append(nouveau_chemin)

    # Tri pour un affichage dans un ordre stable (ordre lexicographique)
    chemins_trouves.sort()
    return chemins_trouves


def longueur_chemin(matrice, chemin):
    """Somme des valeurs des arcs d'un chemin."""
    longueur = 0
    for position in range(len(chemin) - 1):
        longueur = longueur + matrice[chemin[position]][chemin[position + 1]]
    return longueur


def afficher_chemins_critiques(matrice, chemins, duree_totale):
    """Affiche les chemins critiques et vérifie que leur longueur = durée du projet."""
    afficher("Nombre de chemins critiques : " + str(len(chemins)))
    numero = 1
    for chemin in chemins:
        morceaux = []
        for sommet in chemin:
            morceaux.append(str(sommet))
        longueur = longueur_chemin(matrice, chemin)
        afficher("Chemin critique n°" + str(numero) + " : " + " -> ".join(morceaux)
                 + "   (longueur = " + str(longueur) + ")")
        if longueur != duree_totale:
            afficher("   ATTENTION : cette longueur est différente de la durée du projet !")
        numero = numero + 1


def afficher_recapitulatif(duree_sommet, rangs, dates_tot, dates_tard,
                           marges_totales, marges_libres):
    """Tableau final regroupant tous les résultats, sommet par sommet."""
    omega = len(rangs) - 1
    lignes = []
    for sommet in range(len(rangs)):
        if sommet == 0:
            nom = "0 (alpha)"
        elif sommet == omega:
            nom = str(sommet) + " (omega)"
        else:
            nom = str(sommet)
        if marges_totales[sommet] == 0:
            critique = "oui"
        else:
            critique = "non"
        lignes.append([nom, str(duree_sommet[sommet]), str(rangs[sommet]),
                       str(dates_tot[sommet]), str(dates_tard[sommet]),
                       str(marges_totales[sommet]), str(marges_libres[sommet]), critique])
    affichage.afficher_tableau(["Tâche", "Durée", "Rang", "Plus tôt", "Plus tard",
                                "Marge totale", "Marge libre", "Critique"], lignes)
