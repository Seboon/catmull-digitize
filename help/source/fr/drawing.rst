Tracer des courbes
==================

Cette page décrit le dessin commun à toutes les méthodes.

Nœuds lisses et nœuds anguleux
------------------------------

Chaque **clic gauche** pose un nœud.

* Un **nœud lisse** (clic simple) : la courbe y passe sans cassure.
* Un **nœud anguleux** (:kbd:`Ctrl` + clic) : la courbe s'y brise. Il est
  affiché par un carré.

Deux nœuds anguleux consécutifs sont reliés par une **ligne droite** : maintenez
:kbd:`Ctrl` pour dessiner une portion en ligne brisée, relâchez pour revenir aux courbes.

.. list-table::
   :widths: 50 50
   :class: pairs

   * - .. figure:: ../_static/img/smooth_progress.png
          :width: 100%

          Nœuds lisses : la courbe passe par chaque point.
     - .. figure:: ../_static/img/cusp_nodes.png
          :width: 100%

          Deux nœuds anguleux au milieu : la portion entre eux est droite.

Trait plein et pointillés
-------------------------

Avec une spline de Catmull-Rom, la forme d'un segment dépend aussi du point
suivant. C'est pourquoi :

* à chaque clic, seul l’**avant-dernier segment** passe en trait plein : il ne
  changera plus ;
* le dernier segment et celui qui suit la souris restent en **pointillés**.

Un segment qui se termine sur un nœud anguleux, ou un segment tracé, est validé
immédiatement : il ne dépend plus du clic suivant. Le principe de la courbe est
détaillé dans :doc:`algorithm`.

Corriger et annuler
-------------------

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Touche
     - Action
   * - **Retour arrière**
     - Retire le dernier nœud. Le curseur revient à sa position pour que l'aperçu ne saute pas.
   * - :kbd:`Échap`
     - Abandonne toute la forme en cours.
   * - :kbd:`V`
     - Affiche ou masque les sommets du tracé.
   * - :kbd:`Ctrl` + :kbd:`Z`
     - Après validation : annule la création ou la modification (pile d'annulation de la couche).

Un clic sur le même point que le précédent est refusé (message dans la barre de messages).

Validité de la géométrie
------------------------

Pendant le dessin, une **croix verte** signale un problème de géométrie,
par exemple un polygone qui se recoupe. Corrigez le tracé avant de valider.
