# Notice de lancement

**Projet :** contrôle de la réflexion d'une onde à 40 GHz par la lumière (silicium)

## Installation
Python 3.8 ou plus, puis :

    pip install numpy matplotlib

`tkinter` est fourni avec Python. Sous Linux, s'il manque : `sudo apt install python3-tk`.

## Lancement

    python photoreflexion.py

## Utilisation
1. **Curseur « Éclairage »** : la conductivité, le % de puissance réfléchie, le % de puissance entrant dans le matériau et leur somme se mettent à jour. Les points correspondants sont marqués sur la courbe de gauche.
2. **Curseurs « État 0 » et « État 1 »** : éclairages associés aux bits 0 et 1 (traits pointillés sur la courbe de gauche). Le bouton « Niveaux de contraste maximal » règle automatiquement les deux niveaux.
3. **Zone « Message binaire »** : saisir des 0 et des 1 (par défaut 10110010).
4. **Bouton « Lancer la modulation »** : affiche le message, l'éclairage appliqué et la puissance réfléchie au cours du temps.

## Paramètres du matériau
Les valeurs de silicium (conductivité dans l'obscurité, mobilités, durée de vie, etc.) sont des valeurs typiques regroupées en tête de `photoreflexion.py`, section « MATÉRIAU ». **Remplacez-les par celles de la fiche technique du sujet** si elles diffèrent.
