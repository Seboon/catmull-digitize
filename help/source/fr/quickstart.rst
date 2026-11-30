Premier dessin
==============

Ce tutoriel dessine un premier polygone en quelques clics.

#. Sélectionnez une **couche de polygones** dans le panneau des couches et
   **passez-la en édition** (:guilabel:`Basculer en mode édition`).
   Le bouton de l'outil devient actif.
#. Cliquez sur le bouton de l'outil, ou appuyez sur :kbd:`D`.
#. **Clic gauche** pour poser des points : la courbe passe par chacun d'eux.
   La partie en **trait plein** est validée, la partie en **pointillés** dépend
   encore de votre prochain clic.

   .. image:: ../_static/img/polygon_progress.png
      :alt: Polygone en cours de dessin
      :width: 480px

#. Pour un angle vif, maintenez :kbd:`Ctrl` en cliquant (nœud anguleux).
#. Un point mal placé ? **Retour arrière** le retire. :kbd:`Échap` abandonne la forme.
#. Pour terminer, **clic droit** : la forme est fermée par une ligne droite.
   Pour une fermeture sans angle, voir :ref:`fr-smooth-closing`.
#. Renseignez les attributs si le formulaire s'ouvre : l'entité est créée.

.. tip::

   Au clic droit, la forme s'arrête à l’**avant-dernier** point : le dernier
   clic sert seulement à orienter la fin de la courbe (voir :doc:`finishing`).

La même méthode fonctionne sur une couche de **lignes**. Sur une couche de
**points**, l'outil crée des points le long de la courbe (voir :doc:`methods/points`).
