Questions fréquentes
====================

Le bouton de l'outil est grisé.
   La couche courante doit être une couche vectorielle **en édition**. Pour
   *Ajouter/Remplir un anneau*, *Remodeler* et *Diviser*, elle doit aussi contenir
   au moins une géométrie (voir :doc:`interface`).

Ma forme ne va pas jusqu'à mon dernier clic.
   C'est voulu : le dernier clic oriente la fin de la courbe. Terminez par un
   nœud anguleux (:kbd:`Ctrl` + clic) pour que la forme aille jusqu'à lui
   (voir :doc:`finishing`).

Le double-clic sur le premier point ne ferme pas la forme.
   * Activez l’**accrochage** et l’**auto-accrochage** : le double-clic doit tomber
     exactement sur le premier point (carré magenta).
   * Il faut au moins 3 nœuds.
   * Après le double-clic, la forme reste en **ajustement** : validez par un clic droit
     (voir :doc:`finishing`).

« Clic sur le même point que le précédent ».
   Un nœud ne peut pas être posé sur le précédent ; déplacez légèrement la souris.

La division ou le remodelage ne fait rien.
   * Des entités sont-elles sélectionnées ? Seules celles-ci sont alors traitées.
   * La ligne de division doit traverser complètement l'entité ; la ligne de
     remodelage doit couper sa limite au moins deux fois.
   * Une géométrie invalide doit être réparée d'abord
     (:menuselection:`Vecteur --> Outils de géométrie --> Vérifier la validité`).

Les points le long de la courbe sont trop serrés ou trop espacés.
   L'espacement est en **unités de la carte** : dans un projet en degrés, une
   valeur de 10 représente 10 degrés. Utilisez un SCR projeté.

Une croix verte apparaît pendant le dessin.
   Elle signale une géométrie invalide (polygone qui se recoupe…). Annulez les
   derniers nœuds avec **Retour arrière** et reprenez le tracé.

J'ai perdu ma forme en changeant de couche.
   Elle n'est abandonnée que si vous **arrêtez l'édition** de la couche courante.
   Sur une couche non éditable, elle reste affichée : revenez sur une couche
   éditable pour la terminer.

Mes courbes ont trop de sommets, ou pas assez.
   Réglez la **densité régulière** (*Distance maximale entre sommets*) dans les
   paramètres : les sommets sont espacés de la même façon sur toute la courbe
   (voir :doc:`algorithm` et, pour le choix de la valeur, :doc:`archaeology`).
