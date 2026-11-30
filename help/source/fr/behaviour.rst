Bon à savoir
============

Changer de couche pendant le dessin
-----------------------------------

La forme en cours n'est pas perdue quand vous changez de couche courante :

* **polygone ↔ ligne** : elle est redessinée dans le type de la nouvelle couche ;
* **couche de points** : la méthode passe sur :doc:`methods/points` ;
* **couche non éditable** : la forme reste affichée ; revenez sur une couche
  éditable pour la terminer.

La forme est abandonnée seulement si vous **arrêtez l'édition** de la couche courante.

Utiliser d'autres outils pendant le dessin
------------------------------------------

Vous pouvez passer momentanément à un autre outil (déplacement, zoom) : la forme
est conservée tant qu'une couche est en édition. Les flèches du clavier déplacent
la carte sans interrompre le dessin.

Les raccourcis du dessin (**Retour arrière**, :kbd:`Échap`, :kbd:`V`) ne sont actifs
que lorsque la carte a le focus : ils ne gênent pas les autres outils de QGIS.

À la validation d'une forme
---------------------------

* La géométrie est **reprojetée dans le SCR de la couche** si celui-ci diffère
  de celui du projet.
* Elle est convertie dans le **type de la couche** (simple ou multi, avec Z/M
  si besoin, valeurs par défaut de QGIS pour Z et M).
* La création passe par les **outils de QGIS** : formulaire d'attributs,
  valeurs par défaut et option *Réutiliser les dernières valeurs saisies* sont respectés
  (:menuselection:`Options --> Numérisation`).
* L'option d’**évitement des intersections** du projet est appliquée aux polygones
  (numériser, remplir un anneau, remodeler).
