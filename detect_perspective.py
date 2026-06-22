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


def analyser_perspective_v3(image_path):
    img = cv2.imread(image_path)
    if img is None:
        print("Erreur de chargement.")
        return

    output_img = img.copy()
    h, w, _ = img.shape

    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gray, (5, 5), 0)
    edges = cv2.Canny(blur, 60, 180)  # Filtre un peu plus restrictif

    lines = cv2.HoughLinesP(
        edges, 1, np.pi / 180, threshold=130, minLineLength=120, maxLineGap=8
    )

    valid_lines = []
    if lines is not None:
        for line in lines:
            x1, y1, x2, y2 = line[0]
            if abs(y2 - y1) < 10:  # Ignorer les lignes trop horizontales
                continue
            valid_lines.append((x1, y1, x2, y2))
            cv2.line(output_img, (x1, y1), (x2, y2), (255, 0, 0), 2)

    intersections = []
    nb_lignes = len(valid_lines)

    for i in range(nb_lignes):
        for j in range(i + 1, nb_lignes):
            pt = calculer_intersection(valid_lines[i], valid_lines[j])
            if pt:
                px, py = pt
                if -w < px < w * 2 and -h < py < h * 2:
                    intersections.append((px, py))

    total_intersections = len(intersections)

    # Cas limites : Pas assez de données pour juger
    if total_intersections < 30:
        verdict = "INDETERMINE (Pas assez de structures géométriques)"
        print(f"\n--- ANALYSE DE {image_path} ---")
        print(f"Intersections insuffisantes ({total_intersections}).")
        return

    # Grille spatiale
    taille_case = 50
    cases = {}
    for px, py in intersections:
        case_id = (px // taille_case, py // taille_case)
        cases[case_id] = cases.get(case_id, 0) + 1

    # --- LOGIQUE STATISTIQUE NORMALISÉE ---
    # On trie les cases par leur nombre d'intersections décroissant
    valeurs_cases = sorted(cases.values(), reverse=True)

    # On prend la case la plus forte (Top 1) et on calcule sa domination
    # par rapport à la moyenne des autres cases occupées.
    top1_case = valeurs_cases[0]
    moyenne_autres = (
        np.mean(valeurs_cases[1:]) if len(valeurs_cases) > 1 else 1
    )

    # Le ratio de domination : combien de fois le point de fuite principal
    # est plus dense que le "bruit" moyen du reste de l'image.
    ratio_domination = top1_case / moyenne_autres if moyenne_autres > 0 else 0

    # Règle empirique stable : une vraie perspective implique un point de fuite
    # qui domine nettement le reste de l'anarchie de l'image.
    est_ia = ratio_domination < 12.0

    # --- AFFICHAGE ---
    verdict = "VERDICT : IA DETECTEE" if est_ia else "VERDICT : REELLE"
    couleur_texte = (0, 0, 255) if est_ia else (0, 255, 0)

    cv2.rectangle(output_img, (10, 10), (450, 60), (0, 0, 0), -1)
    cv2.putText(
        output_img,
        f"{verdict} ({ratio_domination:.1f})",
        (20, 45),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6,
        couleur_texte,
        2,
    )

    print(f"\n--- ANALYSE DE {image_path} ---")
    print(f"Intersections totales  : {total_intersections}")
    print(f"Cases actives          : {len(valeurs_cases)}")
    print(f"Top 1 Case / Moyenne   : {top1_case} / {moyenne_autres:.1f}")
    print(f"Ratio de Domination    : {ratio_domination:.2f} (Seuil Réelle >= 12.0)")
    print(verdict)


if __name__ == "__main__":
    # Teste tes trois nouvelles images à la suite
    analyser_perspective_v3("ai2.jpg")
    analyser_perspective_v3("reel2.jpg")
    analyser_perspective_v3("reel3.jpg")