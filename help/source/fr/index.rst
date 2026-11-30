Catmull-Digitize
=================

*English version:* `documentation in English <../en/index.html>`_

**Catmull-Digitize** est un plugin QGIS pour dessiner des formes qui mêlent
courbes et lignes droites avec un seul outil, sans changer d'outil de numérisation.

Les courbes sont calculées par une spline de **Catmull-Rom centripète** : la courbe
passe exactement par chaque point cliqué, et les extrémités d'une forme fermée
peuvent être lissées entre elles.

.. figure:: ../_static/img/hero_features_fr.png
   :alt: Fonctionnalités de Catmull-Digitize
   :width: 100%

   Ce que fait l'outil : des formes mêlant courbes et angles droits, une fermeture
   lisse, l'accrochage et le traçage, des points le long d'une courbe, et la même
   saisie pour ajouter ou remplir un anneau, remodeler et diviser des entités.

Le plugin permet de :

* numériser des lignes et des polygones en mêlant nœuds lisses et nœuds anguleux ;
* ajouter ou remplir des anneaux, remodeler et diviser des entités avec ces mêmes courbes ;
* créer des points à intervalle régulier le long d'une courbe ;
* utiliser l'accrochage et le traçage de QGIS pendant le dessin ;
* personnaliser les raccourcis clavier, le style du tracé et les paramètres de la courbe.

Par où commencer ?
------------------

* Première utilisation : :doc:`installation` puis :doc:`quickstart`.
* Pour bien maîtriser le tracé : :doc:`drawing` et :doc:`finishing`.
* Pour une opération précise : la page de la méthode (menu *Méthodes*).
* Toutes les touches sur une seule page : :doc:`shortcuts`.
* Comprendre l'algorithme de courbe : :doc:`algorithm`.
* Vectoriser des relevés archéologiques : :doc:`archaeology`.

.. toctree::
   :caption: Prise en main
   :hidden:

   installation
   quickstart
   interface

.. toctree::
   :caption: Dessiner
   :hidden:

   drawing
   finishing
   snapping
   behaviour

.. toctree::
   :caption: Méthodes
   :hidden:

   methods/digitize
   methods/rings
   methods/reshape
   methods/split
   methods/points

.. toctree::
   :caption: Pour aller plus loin
   :hidden:

   algorithm
   archaeology

.. toctree::
   :caption: Configuration
   :hidden:

   settings
   shortcuts

.. toctree::
   :caption: Aide
   :hidden:

   faq
   changelog
