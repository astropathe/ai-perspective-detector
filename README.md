# AI Perspective Checker 🔍

Un outil d'analyse géométrique en Python permettant de détecter les incohérences de perspective souvent présentes dans les images générées par Intelligence Artificielle.

## Principe de fonctionnement

Les générateurs d'images actuels ont du mal à respecter la cohérence physique globale d'une scène 3D. Ce projet utilise la vision par ordinateur classique pour isoler et analyser la convergence des structures :

1. **Prétraitement :** Passage en niveaux de gris et filtre de Canny pour la détection des contours.
2. **Extraction :** Utilisation de la **Transformée de Hough (Probabiliste)** pour extraire les lignes de structure.
3. **Calcul mathématique :** Calcul de toutes les intersections de lignes deux à deux.
4. **Analyse de densité (Binning) :** Analyse spatiale par grille (cases de 50x50px) pour mesurer la concentration des points de fuite face au bruit géométrique.
5. **Verdict :** Calcul d'un *Ratio de Cohérence* dynamique.

## Stack Technique

* **OS de développement :** Parrot OS / Linux
* **Langage :** Python 3.13+
* **Bibliothèques :** OpenCV (`cv2`), NumPy
