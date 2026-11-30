Paramètres
==========

Ouvrez les paramètres avec le bouton de la barre d'outils ou :kbd:`P`.
:kbd:`²` ouvre directement l'onglet *Paramètres*, :kbd:`Maj` + :kbd:`²` l'onglet *Raccourcis*.

Les changements de style et de courbe sont visibles **en direct** sur la forme
en cours de dessin.

Onglet Paramètres
-----------------

.. image:: ../_static/img/settings_parameters_fr.png
   :alt: Onglet des paramètres

.. list-table::
   :header-rows: 1
   :widths: 32 68

   * - Réglage
     - Effet
   * - Épaisseur du trait
     - Épaisseur du tracé et taille des sommets.
   * - Couleur du trait / Couleur de remplissage
     - Couleurs du tracé et du remplissage des polygones en cours de dessin.
   * - Tension de la courbe
     - Paramétrage de la spline, de 0 à 1 : 0 = uniforme, **0,5 = centripète**
       (par défaut, sans boucles ni rebroussements), 1 = chordale (courbe plus ample).
       Voir :doc:`algorithm`.
   * - Sommets entre deux points cliqués
     - Nombre de sommets intermédiaires calculés entre deux points cliqués
       (0 à 50, 10 par défaut). Plus la valeur est grande, plus la courbe est lisse
       et la géométrie lourde. Voir :doc:`algorithm`.
   * - Distance maximale entre sommets (densité régulière)
     - **Densité régulière** : quand une valeur est donnée, les sommets des courbes sont
       répartis régulièrement, jamais plus loin que cette distance (unités de la carte),
       quelle que soit la longueur des segments ; le réglage précédent est alors grisé.
       *Off* (0, par défaut) : le nombre de nœuds ci-dessus est utilisé.
       Voir :doc:`algorithm`.
   * - Espacement des points le long de la courbe
     - Distance entre les points créés par la méthode :doc:`methods/points`,
       en unités de la carte. **Disponible seulement quand la couche active est une
       couche de points** : le réglage est grisé sinon.

Survolez un réglage pour afficher une bulle d'aide résumant son effet.

Onglet Raccourcis
-----------------

Voir :doc:`shortcuts`.

Onglet À propos
---------------

.. image:: ../_static/img/settings_about_fr.png
   :alt: Onglet À propos

Lien vers cette documentation et coordonnées de l'auteur.

Boutons
-------

* :guilabel:`Appliquer` enregistre les valeurs sans fermer la fenêtre.
* :guilabel:`OK` enregistre et ferme.
* :guilabel:`Annuler` revient à l'état d'ouverture (ou du dernier :guilabel:`Appliquer`),
  y compris pour les raccourcis.
* :guilabel:`Restaurer les valeurs par défaut` remet les valeurs d'origine ; elles ne
  sont enregistrées qu'avec :guilabel:`OK` ou :guilabel:`Appliquer`.
