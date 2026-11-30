import pygame
import random
import sys

# ============================================================
# GRAND LABYRINTHE - EDITION BOULE & SORTIE
# Compatible Pygame / EduPython
# ============================================================

pygame.init()
pygame.display.set_caption("Grand Labyrinthe 2D")

LARGEUR, HAUTEUR = 1200, 700
TAILLE_CASE = 64
COLONNES, LIGNES = 45, 45  # Gros labyrinthe (modifiable facilement)
IMAGES_PAR_SECONDE = 60

ecran = pygame.display.set_mode((LARGEUR, HAUTEUR))
horloge = pygame.time.Clock()

police = pygame.font.SysFont("consolas", 20, bold=True)
grande_police = pygame.font.SysFont("consolas", 48, bold=True)

JAUNE = (225, 200, 120)
BLANC = (245, 240, 220)
VERT = (75, 235, 130)
COULEUR_BOULE = (55, 145, 255)
REFLET_BOULE = (170, 215, 255)
NOIR = (10, 9, 7)


def creer_papier_peint_chevrons(taille, variante=0):
    """Reproduit le motif papier peint jaune/olive a chevrons et rayures."""
    surf = pygame.Surface((taille, taille))

    # Teintes de base (avec legeres variations selon la case)
    teintes = [
        ((178, 174, 98), (154, 150, 78), (126, 122, 58)),
        ((184, 180, 102), (160, 156, 82), (132, 128, 62)),
        ((170, 166, 92), (146, 142, 74), (118, 114, 54)),
        ((188, 184, 108), (164, 160, 86), (134, 130, 64)),
    ]
    fond, bande_foncee, chevron_col = teintes[variante % len(teintes)]
    surf.fill(fond)

    # Rayures verticales repetees
    pas_x = max(8, taille // 4)
    for x0 in range(0, taille, pas_x):
        largeur_bande = max(2, pas_x // 4)
        pygame.draw.rect(surf, bande_foncee, (x0, 0, largeur_bande, taille))

        # Double chevron centre sur chaque bande
        cx = x0 + pas_x // 2
        for cy in range(taille // 4, taille + taille // 2, taille // 2):
            h = max(4, taille // 10)
            w = max(4, pas_x // 3)
            # Chevron superieur
            pygame.draw.lines(
                surf,
                chevron_col,
                False,
                [(cx - w, cy + h // 2), (cx, cy - h // 2), (cx + w, cy + h // 2)],
                max(2, taille // 24),
            )
            # Chevron inferieur
            cy2 = cy + max(5, taille // 11)
            pygame.draw.lines(
                surf,
                chevron_col,
                False,
                [(cx - w, cy2 + h // 2), (cx, cy2 - h // 2), (cx + w, cy2 + h // 2)],
                max(2, taille // 24),
            )

    # Legere usure / taches en haut et en bas de la case
    rng = random.Random(100 + variante)
    for _ in range(28):
        tx = rng.randint(0, taille - 1)
        ty = rng.choice([rng.randint(0, 8), rng.randint(taille - 9, taille - 1)])
        r = rng.randint(1, 3)
        pygame.draw.circle(surf, (115, 110, 52), (tx, ty), r)

    return surf


variantes_mur = [creer_papier_peint_chevrons(TAILLE_CASE, i) for i in range(4)]

# ---------------- GENERATION DU GROS LABYRINTHE ----------------
labyrinthe = [[1 for _ in range(COLONNES)] for _ in range(LIGNES)]


def generer_labyrinthe():
    for y in range(LIGNES):
        for x in range(COLONNES):
            labyrinthe[y][x] = 1

    pile = [(1, 1)]
    labyrinthe[1][1] = 0
    while pile:
        x, y = pile[-1]
        directions = [(0, -2), (0, 2), (-2, 0), (2, 0)]
        random.shuffle(directions)
        for dx, dy in directions:
            nx, ny = x + dx, y + dy
            if 1 <= nx < COLONNES - 1 and 1 <= ny < LIGNES - 1 and labyrinthe[ny][nx] == 1:
                labyrinthe[y + dy // 2][x + dx // 2] = 0
                labyrinthe[ny][nx] = 0
                pile.append((nx, ny))
                break
        else:
            pile.pop()

    # Quelques ouvertures supplementaires pour rendre la navigation agreable
    for _ in range(110):
        x = random.randint(2, COLONNES - 3)
        y = random.randint(2, LIGNES - 3)
        if labyrinthe[y][x] == 1:
            voisins = sum(
                1 for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                if labyrinthe[y + dy][x + dx] == 0
            )
            if voisins >= 2 and random.random() < 0.55:
                labyrinthe[y][x] = 0

    labyrinthe[LIGNES - 2][COLONNES - 2] = 0


def reinitialiser_partie():
    global joueur, camera, position_sortie, gagne
    generer_labyrinthe()
    joueur = pygame.Vector2(TAILLE_CASE * 1.5, TAILLE_CASE * 1.5)
    camera = pygame.Vector2(0, 0)
    position_sortie = pygame.Vector2(
        (COLONNES - 2) * TAILLE_CASE + TAILLE_CASE / 2,
        (LIGNES - 2) * TAILLE_CASE + TAILLE_CASE / 2,
    )
    gagne = False


reinitialiser_partie()

# ---------------- COLLISIONS & DESSIN ----------------
def peut_bouger(x, y, rayon=16):
    for px, py in (
        (x - rayon, y - rayon),
        (x + rayon, y - rayon),
        (x - rayon, y + rayon),
        (x + rayon, y + rayon),
    ):
        cx, cy = int(px // TAILLE_CASE), int(py // TAILLE_CASE)
        if not (0 <= cx < COLONNES and 0 <= cy < LIGNES) or labyrinthe[cy][cx] == 1:
            return False
    return True


def position_ecran(pos):
    return int(pos.x - camera.x), int(pos.y - camera.y)


def dessiner_monde():
    debut_x = max(0, int(camera.x // TAILLE_CASE))
    debut_y = max(0, int(camera.y // TAILLE_CASE))
    fin_x = min(COLONNES, debut_x + LARGEUR // TAILLE_CASE + 3)
    fin_y = min(LIGNES, debut_y + HAUTEUR // TAILLE_CASE + 3)

    for y in range(debut_y, fin_y):
        for x in range(debut_x, fin_x):
            rectangle = pygame.Rect(
                int(x * TAILLE_CASE - camera.x),
                int(y * TAILLE_CASE - camera.y),
                TAILLE_CASE,
                TAILLE_CASE,
            )
            if labyrinthe[y][x] == 1:
                ecran.blit(variantes_mur[(x * 3 + y * 7) % 4], rectangle)
                pygame.draw.rect(ecran, (105, 91, 48), rectangle, 1)
            else:
                pygame.draw.rect(ecran, (112, 94, 53), rectangle)
                for k in range(3):
                    px = rectangle.x + (x * 17 + y * 11 + k * 19) % TAILLE_CASE
                    py = rectangle.y + (x * 7 + y * 23 + k * 13) % TAILLE_CASE
                    ecran.set_at(
                        (max(0, min(LARGEUR - 1, px)), max(0, min(HAUTEUR - 1, py))),
                        (143, 122, 72),
                    )


def dessiner_sortie():
    x, y = position_ecran(position_sortie)
    pygame.draw.circle(ecran, (20, 70, 35), (x, y), 24)
    pygame.draw.circle(ecran, VERT, (x, y), 24, 4)
    etiquette = police.render("SORTIE", True, VERT)
    ecran.blit(etiquette, etiquette.get_rect(center=(x, y - 38)))


def dessiner_boule():
    x, y = position_ecran(joueur)
    pygame.draw.circle(ecran, (12, 10, 8), (x, y + 2), 18)
    pygame.draw.circle(ecran, COULEUR_BOULE, (x, y), 15)
    pygame.draw.circle(ecran, REFLET_BOULE, (x - 5, y - 5), 5)


def dessiner_eclairage():
    obscurite = pygame.Surface((LARGEUR, HAUTEUR), pygame.SRCALPHA)
    obscurite.fill((0, 0, 0, 130))
    jx, jy = position_ecran(joueur)
    for rayon in range(240, 0, -6):
        transparence = int(130 * (1 - rayon / 240) ** 1.5)
        pygame.draw.circle(obscurite, (0, 0, 0, transparence), (jx, jy), rayon)
    ecran.blit(obscurite, (0, 0))


def dessiner_minicarte():
    taille = 155
    surface_carte = pygame.Surface((taille, taille))
    surface_carte.fill((15, 13, 9))
    echelle = taille / COLONNES

    for y in range(LIGNES):
        for x in range(COLONNES):
            if labyrinthe[y][x] == 0:
                pygame.draw.rect(
                    surface_carte,
                    (150, 132, 83),
                    (int(x * echelle), int(y * echelle), 3, 3),
                )

    pygame.draw.circle(
        surface_carte,
        COULEUR_BOULE,
        (int(joueur.x / TAILLE_CASE * echelle), int(joueur.y / TAILLE_CASE * echelle)),
        3,
    )
    pygame.draw.circle(
        surface_carte,
        VERT,
        (int((COLONNES - 2) * echelle), int((LIGNES - 2) * echelle)),
        3,
    )

    ecran.blit(surface_carte, (LARGEUR - taille - 18, 18))
    pygame.draw.rect(ecran, JAUNE, (LARGEUR - taille - 18, 18, taille, taille), 2)


def dessiner_interface():
    boite = pygame.Rect(16, 16, 330, 82)
    pygame.draw.rect(ecran, (15, 13, 9), boite)
    pygame.draw.rect(ecran, JAUNE, boite, 2)
    ecran.blit(police.render("OBJECTIF : TROUVER LA SORTIE", True, BLANC), (28, 28))
    ecran.blit(police.render("FLECHES / ZQSD  |  SHIFT : COURIR", True, JAUNE), (28, 58))


# ---------------- BOUCLE PRINCIPALE ----------------
en_cours = True

while en_cours:
    delta_temps = min(horloge.tick(IMAGES_PAR_SECONDE) / 1000.0, 0.05)

    for evenement in pygame.event.get():
        if evenement.type == pygame.QUIT:
            en_cours = False
        elif evenement.type == pygame.KEYDOWN:
            if evenement.key == pygame.K_ESCAPE:
                en_cours = False
            elif evenement.key == pygame.K_r:
                reinitialiser_partie()

    if not gagne:
        touches = pygame.key.get_pressed()
        vitesse = 280 if (touches[pygame.K_LSHIFT] or touches[pygame.K_RSHIFT]) else 185

        direction = pygame.Vector2(0, 0)
        if touches[pygame.K_z] or touches[pygame.K_UP]:
            direction.y -= 1
        if touches[pygame.K_s] or touches[pygame.K_DOWN]:
            direction.y += 1
        if touches[pygame.K_q] or touches[pygame.K_LEFT]:
            direction.x -= 1
        if touches[pygame.K_d] or touches[pygame.K_RIGHT]:
            direction.x += 1

        if direction.length_squared() > 0:
            direction = direction.normalize()

        nx = joueur.x + direction.x * vitesse * delta_temps
        ny = joueur.y + direction.y * vitesse * delta_temps

        if peut_bouger(nx, joueur.y):
            joueur.x = nx
        if peut_bouger(joueur.x, ny):
            joueur.y = ny

        cible_x = joueur.x - LARGEUR / 2
        cible_y = joueur.y - HAUTEUR / 2
        camera.x += (cible_x - camera.x) * min(1, delta_temps * 6)
        camera.y += (cible_y - camera.y) * min(1, delta_temps * 6)
        camera.x = max(0, min(camera.x, COLONNES * TAILLE_CASE - LARGEUR))
        camera.y = max(0, min(camera.y, LIGNES * TAILLE_CASE - HAUTEUR))

        if joueur.distance_to(position_sortie) < 32:
            gagne = True

    ecran.fill(NOIR)
    dessiner_monde()
    dessiner_sortie()
    dessiner_boule()
    dessiner_eclairage()
    dessiner_minicarte()
    dessiner_interface()

    if gagne:
        voile = pygame.Surface((LARGEUR, HAUTEUR), pygame.SRCALPHA)
        voile.fill((5, 15, 10, 210))
        ecran.blit(voile, (0, 0))

        titre = grande_police.render("BRAVO ! TU AS TROUVE LA SORTIE !", True, VERT)
        ecran.blit(titre, titre.get_rect(center=(LARGEUR // 2, HAUTEUR // 2 - 30)))

        sous_titre = police.render("Appuie sur R pour un nouveau labyrinthe", True, BLANC)
        ecran.blit(sous_titre, sous_titre.get_rect(center=(LARGEUR // 2, HAUTEUR // 2 + 30)))

    pygame.display.flip()

pygame.quit()
sys.exit()