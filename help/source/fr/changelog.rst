Historique des versions
=======================

1.1
---

* Onglet « À propos » réorganisé (version, contacts, copyright).
* Compatible **QGIS 4** (Qt6), toujours compatible QGIS 3.30 et suivants.
* Moteur de courbe réécrit : annulation fiable, mise à jour en direct de la tension
  et du nombre de nœuds, fermeture lisse ajustable.
* Géométries créées dans le SCR et le type de la couche (simple/multi, Z/M).
* Évitement des intersections respecté ; remodelage et division corrigés.
* Nouvelle méthode **Points le long de la courbe** (couches de points).
* **Densité régulière** : distance maximale entre les sommets des courbes, au lieu
  d'un nombre fixe par segment.
* Anneaux, remodelage et division disponibles seulement si la couche contient des géométries.
* La forme en cours s'adapte au changement de couche au lieu d'être perdue.
* Les raccourcis :kbd:`Échap`, **Retour arrière** et :kbd:`V` ne gênent plus
  les autres outils de QGIS.
* Raccourcis à touche de modification seule (:kbd:`Ctrl`, :kbd:`Maj`, :kbd:`Alt`) enregistrés.
* Fenêtre des paramètres ajustée à son contenu ; bulles d'aide sur la tension et le
  nombre de nœuds ; espacement des points actif seulement sur une couche de points.
* Fenêtre des paramètres et noms des actions traduits selon la langue de QGIS
  (français, sinon anglais) ; documentation bilingue.
* Raccourcis d'accès direct aux onglets actifs même quand l'outil n'est pas sélectionné.

1.0
---

* Première version.
