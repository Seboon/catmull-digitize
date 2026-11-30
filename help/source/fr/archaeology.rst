Dessin archéologique
====================

Le plugin convient bien à la vectorisation de **relevés archéologiques** (plans,
coupes, mobilier) : les contours de pierres et les limites d'unités stratigraphiques
alternent des courbes souples et des angles vifs, que l'outil dessine sans changer
d'outil.

Préparer le dessin
------------------

* Travaillez sur un **fond géoréférencé** (relevé scanné, orthophotographie) dans un
  **système projeté en mètres**, ou dans le repère local du chantier.
* Activez l’**accrochage** et l’**auto-accrochage** : indispensables pour fermer
  les contours en continuité (voir :ref:`fr-smooth-closing`).
* Activez l’**évitement des intersections** du projet pour des polygones jointifs
  (unités stratigraphiques, structures en contact) : chaque nouveau polygone
  s'arrête au bord des polygones existants.

Régler la densité des sommets
-----------------------------

Utilisez la **densité régulière** (:doc:`settings`, *Distance maximale entre
sommets*) : les sommets sont espacés de la même façon sur toutes les courbes.
Une règle simple consiste à partir de l'échelle de publication :

   **distance entre sommets = finesse visée sur le papier × dénominateur de l'échelle**

Avec une finesse de 0,25 mm sur le papier (une épaisseur de trait fin) :

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - Échelle de publication
     - Distance maximale entre sommets
   * - 1:10
     - 0,0025 m (2,5 mm)
   * - 1:20
     - 0,005 m (5 mm)
   * - 1:50
     - 0,0125 m (12,5 mm)
   * - 1:100
     - 0,025 m (2,5 cm)

Une valeur plus petite alourdit les géométries sans gain visible à l'impression.
Ces valeurs sont des repères : adaptez-les à la précision de votre relevé.

Dessiner
--------

* Posez **peu de points**, aux changements de direction : la courbe fait le reste.
  Trop de points rapprochés rendent le contour hésitant.
* Utilisez des **nœuds anguleux** (:kbd:`Ctrl` + clic) pour les arêtes vives
  (pierres taillées, angles de structures, ruptures de pente d'une coupe).
* Pour une **limite commune** entre deux unités, utilisez le **traçage** le long
  du polygone déjà dessiné (voir :doc:`snapping`) : pas de vide ni de chevauchement.
* Fermez les contours de pierres par un **double-clic sur le premier point**, puis
  ajustez la jonction avant de valider.
* Pour corriger un contour existant, utilisez :doc:`methods/reshape` ; pour découper
  une unité, :doc:`methods/split`.

Points réguliers
----------------

Sur une couche de points, :doc:`methods/points` crée des points à intervalle
régulier le long d'un tracé : par exemple des points de nivellement le long d'un
axe de coupe.
