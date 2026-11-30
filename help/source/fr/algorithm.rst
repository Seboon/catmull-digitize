L'algorithme : la spline de Catmull-Rom
=======================================

Le plugin trace ses courbes avec une **spline de Catmull-Rom centripète**. Cette
page explique son principe et ses réglages, et pourquoi l'outil se comporte comme
il le fait.

Principe
--------

Une spline de Catmull-Rom est une courbe d’**interpolation** : elle passe
exactement par chacun des points cliqués (au contraire d'une courbe de Bézier,
qui s'approche de ses points de contrôle sans y passer).

Entre deux points cliqués *P1* et *P2*, le segment de courbe est
une cubique calculée à partir de **quatre points consécutifs** : le point qui précède
*P0*, les deux extrémités, et le point qui suit *P3*.

.. figure:: ../_static/img/algo_principle.png
   :width: 70%

   Le segment rouge entre P1 et P2 dépend aussi de P0 et de P3 : la direction de la
   courbe en P1 et en P2 est donnée par les points voisins.

Il en découle les propriétés que l'on retrouve à l'usage :

* **la courbe passe par tous les points** et sa direction est continue d'un segment
  à l'autre : pas d'angle aux nœuds lisses ;
* **le calcul est local** : déplacer ou ajouter un point ne modifie que les segments
  voisins. C'est pourquoi, pendant le dessin, seuls les derniers segments sont en
  pointillés (voir :doc:`drawing`) : ils attendent le point suivant ;
* **aux extrémités**, il manque un voisin : le plugin ajoute un point fictif tout
  proche de l'extrémité, dans le prolongement du tracé ;
* **un nœud anguleux** arrête la spline et en recommence une autre : deux nœuds
  anguleux consécutifs donnent donc un segment droit.

La tension : uniforme, centripète, chordale
--------------------------------------------

Réglage : *Tension de la courbe* (0 à 1, 0,5 par défaut).

**Comment ça marche.** Pour calculer un segment, la spline parcourt ses quatre points
voisins avec un paramètre (une sorte d'horloge) qui avance de l'un à l'autre. La
tension *α* fixe le « temps » accordé à chaque intervalle : il vaut la distance entre
les deux points élevée à la puissance *α*.

* avec *α* = 0, chaque intervalle dure 1, qu'il soit long ou court : la courbe
  traverse trop vite les grands intervalles et trop lentement les petits, d'où des
  dépassements, voire des boucles, près des points rapprochés ;
* avec *α* = 1, le temps est proportionnel à la distance : la courbe « prend son
  élan » sur les longs intervalles et s'arrondit davantage entre points éloignés ;
* *α* = 0,5 (racine carrée de la distance) est le compromis démontré par Yuksel
  et al. : jamais de boucle ni de rebroussement à l'intérieur d'un segment.

La tension ne change ni le nombre de sommets ni les points par lesquels passe la
courbe : seulement la forme **entre** les points cliqués.

* *α* = 0 (**uniforme**) : la forme d'origine de Catmull et Rom ; elle peut
  faire des boucles ou des rebroussements quand des points sont très rapprochés ;
* *α* = 0,5 (**centripète**, valeur par défaut) : pas de boucle ni
  d'auto-intersection dans un segment, et la courbe suit les points au plus près ;
* *α* = 1 (**chordale**) : courbe plus « ample » entre les points éloignés.

.. figure:: ../_static/img/algo_tension.png
   :width: 70%

   Mêmes points, trois réglages : vert = 0 (uniforme), rouge = 0,5 (centripète),
   bleu = 1 (chordale). La courbe uniforme forme une petite boucle près des deux
   points rapprochés.

**En pratique** : gardez 0,5. Essayez une valeur plus élevée (0,7 à 1) si vos courbes
sont trop « tendues » entre des points espacés, plus faible si vous voulez qu'elles
collent davantage aux segments droits entre les points. Le changement est visible
immédiatement sur la forme en cours.

Le nombre de sommets entre deux points
--------------------------------------

Réglage : *Sommets entre deux points cliqués* (0 à 50, 10 par défaut).

**Comment ça marche.** La spline est une courbe mathématique continue ; pour
l'enregistrer dans une couche, le plugin la **calcule en un nombre fini de
sommets** reliés par de petits segments droits. Pour chaque segment courbe compris
entre deux points cliqués, il évalue la cubique en *n* + 2 valeurs régulièrement
réparties de son paramètre : les deux extrémités (les points cliqués) et *n*
sommets intermédiaires, *n* étant le réglage.

* 0 : seuls les points cliqués sont conservés, le résultat est une ligne brisée ;
* 2 à 5 : courbe anguleuse, géométrie très légère ;
* 10 (par défaut) : courbe lisse à l'œil pour des points cliqués à distance normale ;
* au-delà : plus lisse, mais la géométrie s'alourdit (taille des fichiers, temps
  d'édition, calculs de topologie).

Le nombre est le même pour **tous** les segments, quelle que soit leur longueur : un
segment long paraît donc moins lisse qu'un segment court. Les segments droits (entre
deux nœuds anguleux) ne reçoivent jamais de sommets intermédiaires.

.. list-table::
   :widths: 50 50
   :class: pairs

   * - .. figure:: ../_static/img/nodes_low.png
          :width: 100%

          2 sommets entre chaque paire de points : courbe anguleuse.
     - .. figure:: ../_static/img/nodes_high.png
          :width: 100%

          10 sommets : courbe lisse.

Ce réglage est **ignoré (grisé)** quand une densité régulière est réglée (section
suivante).

La densité des sommets
----------------------

Une courbe est enregistrée dans la couche comme une suite de petits segments
droits. Le plugin propose deux façons de placer ces sommets (voir :doc:`settings`) :

* **un nombre fixe de sommets par segment** (*Sommets entre deux points cliqués*,
  réglage par défaut) : simple, mais un segment court reçoit autant de sommets qu'un
  segment long ;
* **une densité régulière** (*Distance maximale entre sommets*) : les sommets
  sont répartis régulièrement le long de la courbe, jamais plus loin que la distance
  indiquée, quelle que soit la longueur des segments. Les portions droites ne
  reçoivent pas de sommets intermédiaires.

.. list-table::
   :widths: 50 50
   :class: pairs

   * - .. figure:: ../_static/img/density_fixed.png
          :width: 100%

          Nombre fixe : sommets serrés sur les segments courts, espacés sur le long.
     - .. figure:: ../_static/img/density_regular.png
          :width: 100%

          Densité régulière : même espacement partout.

La densité régulière est recommandée pour un rendu homogène, par exemple en
:doc:`dessin archéologique <archaeology>`.

Pour aller plus loin
--------------------

Ressources en anglais :

* `Centripetal Catmull–Rom spline <https://en.wikipedia.org/wiki/Centripetal_Catmull%E2%80%93Rom_spline>`_
  (Wikipédia) : définition, formules et animation comparant les trois paramétrages ;
* `Catmull–Rom spline <https://en.wikipedia.org/wiki/Catmull%E2%80%93Rom_spline>`_
  (Wikipédia) : la spline d'origine et son lien avec les splines d'Hermite ;
* C. Yuksel, S. Schaefer, J. Keyser, `Parameterization and applications of Catmull-Rom curves
  <https://people.engr.tamu.edu/schaefer/research/cr_cad.pdf>`_, *Computer-Aided Design*, 2011 :
  l'article qui démontre les propriétés de la version centripète ;
* `Properties of Catmull–Rom Splines <https://splines.readthedocs.io/euclidean/catmull-rom-properties.html>`_ :
  explications illustrées et comparaisons.
