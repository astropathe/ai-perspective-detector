import cv2
import numpy as np


def calculer_intersection(line1, line2):
    x1, y1, x2, y2 = line1
    x3, y3, x4, y4 = line2
    denom = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    if denom == 0:
        return None
    px = (
        (x1 * y2 - y1 * x2) * (x3 - x4) - (x1 - x2) * (x3 * y4 - y3 * x4)
    ) / denom
    py = (
        (x1 * y2 - y1 * x2) * (y3 - y4) - (y1 - y2) * (x3 * y4 - y3 * x4)
    ) / denom
    return int(px), int(py)


def analyser_perspective_visuelle(image_path):
    img = cv2.imread(image_path)
    if img is None:
        print(f"Erreur : Impossible de charger l'image {image_path}")
        return

    output_img = img.copy()
    h, w, _ = img.shape

    # 1. Prétraitement
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gray, (5, 5), 0)
    edges = cv2.Canny(blur, 50, 150)

    # 2. Détection des lignes
    lines = cv2.HoughLinesP(
        edges, 1, np.pi / 180, threshold=120, minLineLength=100, maxLineGap=10
    )

    valid_lines = []
    if lines is not None:
        for line in lines:
            x1, y1, x2, y2 = line[0]
            # Ignorer l'horizon pur pour ne garder que la perspective
            if abs(y2 - y1) < 8:  
                continue
            valid_lines.append((x1, y1, x2, y2))
            
            # DESSIN : Tracer les lignes détectées en BLEU
            cv2.line(output_img, (x1, y1), (x2, y2), (255, 0, 0), 2)

    # 3. Calcul des intersections
    intersections = []
    nb_lignes = len(valid_lines)

    for i in range(nb_lignes):
        for j in range(i + 1, nb_lignes):
            pt = calculer_intersection(valid_lines[i], valid_lines[j])
            if pt:
                px, py = pt
                if -w < px < w * 2 and -h < py < h * 2:
                    intersections.append((px, py))
                    # DESSIN : Tracer les intersections en JAUNE (pour l'effet visuel)
                    if 0 <= px < w and 0 <= py < h: # Seulement si c'est dans l'écran
                        cv2.circle(output_img, (px, py), 2, (0, 255, 255), -1)

    # 4. Stratégie d'Analyse (Concentration vs Bruit)
    taille_case = 50
    cases = {}
    for px, py in intersections:
        case_id = (px // taille_case, py // taille_case)
        cases[case_id] = cases.get(case_id, 0) + 1

    total_intersections = len(intersections)
    nb_cases_occupees = len(cases)

    # Calculs statistiques
    max_case = max(cases.values()) if cases else 0
    score_concentration = max_case / total_intersections if total_intersections > 0 else 0
    score_bruit = nb_cases_occupees / total_intersections if total_intersections > 0 else 1

    # Ratio de cohérence (La logique qui a bien marché pour tes images)
    if score_bruit > 0:
        ratio_coherence = score_concentration / score_bruit
    else:
        ratio_coherence = 0

    # Décision
    est_ia = ratio_coherence < 2.20

    # 5. Affichage du Verdict sur l'image
    verdict = f"VERDICT: IA DETECTEE" if est_ia else f"VERDICT: PHOTO REELLE"
    couleur_texte = (0, 0, 255) if est_ia else (0, 255, 0)

    cv2.rectangle(output_img, (10, 10), (480, 60), (0, 0, 0), -1)
    cv2.putText(
        output_img, 
        f"{verdict} (Ratio: {ratio_coherence:.2f})", 
        (20, 45), 
        cv2.FONT_HERSHEY_SIMPLEX, 
        0.6, 
        couleur_texte, 
        2
    )

    # 6. Affichage Console & Fenêtre
    print(f"\n--- ANALYSE DE {image_path} ---")
    print(f"Ratio : {ratio_coherence:.2f}")
    print(verdict)

    # L'affichage qui te manquait !
    cv2.imshow("Analyse Visuelle Perspective", output_img)
    cv2.waitKey(0)
    cv2.destroyAllWindows()


if __name__ == "__main__":
    # Teste avec ton image (n'oublie pas de la lancer avec QT_QPA_PLATFORM=xcb)
    analyser_perspective_visuelle("ai2.jpg")