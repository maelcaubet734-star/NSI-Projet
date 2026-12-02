import math
import random
import pygame
from parametres import (
    LARGEUR,
    HAUTEUR,
    TAILLE_CASE,
    COLONNES,
    LIGNES,
    NB_GEMMES,
    JAUNE,
    OR,
    BLANC,
    VERT,
    TURBO_COUL,
    PORTAIL_A,
    PORTAIL_B,
    COULEUR_BOULE,
    REFLET_BOULE,
    NOIR,
)


def creer_papier_peint_chevrons(taille, variante=0):
    surf = pygame.Surface((taille, taille))
    teintes = [
        ((178, 174, 98), (154, 150, 78), (126, 122, 58)),
        ((184, 180, 102), (160, 156, 82), (132, 128, 62)),
        ((170, 166, 92), (146, 142, 74), (118, 114, 54)),
        ((188, 184, 108), (164, 160, 86), (134, 130, 64)),
    ]
    fond, bande_foncee, chevron_col = teintes[variante % len(teintes)]
    surf.fill(fond)

    pas_x = max(8, taille // 4)
    for x0 in range(0, taille, pas_x):
        largeur_bande = max(2, pas_x // 4)
        pygame.draw.rect(surf, bande_foncee, (x0, 0, largeur_bande, taille))

        cx = x0 + pas_x // 2
        for cy in range(taille // 4, taille + taille // 2, taille // 2):
            h = max(4, taille // 10)
            w = max(4, pas_x // 3)
            pygame.draw.lines(
                surf,
                chevron_col,
                False,
                [(cx - w, cy + h // 2), (cx, cy - h // 2), (cx + w, cy + h // 2)],
                max(2, taille // 24),
            )
            cy2 = cy + max(5, taille // 11)
            pygame.draw.lines(
                surf,
                chevron_col,
                False,
                [(cx - w, cy2 + h // 2), (cx, cy2 - h // 2), (cx + w, cy2 + h // 2)],
                max(2, taille // 24),
            )

    rng = random.Random(100 + variante)
    for _ in range(28):
        tx = rng.randint(0, taille - 1)
        ty = rng.choice([rng.randint(0, 8), rng.randint(taille - 9, taille - 1)])
        r = rng.randint(1, 3)
        pygame.draw.circle(surf, (115, 110, 52), (tx, ty), r)

    return surf


class RenduLabyrinthe:
    def __init__(self, ecran, polices):
        self.ecran = ecran
        self.polices = polices
        self.variantes_mur = [creer_papier_peint_chevrons(TAILLE_CASE, i) for i in range(4)]

    def position_ecran(self, modele, pos):
        return int(pos.x - modele.camera.x), int(pos.y - modele.camera.y)

    def dessiner_monde(self, modele):
        debut_x = max(0, int(modele.camera.x // TAILLE_CASE))
        debut_y = max(0, int(modele.camera.y // TAILLE_CASE))
        fin_x = min(COLONNES, debut_x + LARGEUR // TAILLE_CASE + 3)
        fin_y = min(LIGNES, debut_y + HAUTEUR // TAILLE_CASE + 3)

        for y in range(debut_y, fin_y):
            for x in range(debut_x, fin_x):
                rectangle = pygame.Rect(
                    int(x * TAILLE_CASE - modele.camera.x),
                    int(y * TAILLE_CASE - modele.camera.y),
                    TAILLE_CASE,
                    TAILLE_CASE,
                )
                if modele.labyrinthe[y][x] == 1:
                    self.ecran.blit(self.variantes_mur[(x * 3 + y * 7) % 4], rectangle)
                    pygame.draw.rect(self.ecran, (105, 91, 48), rectangle, 1)
                else:
                    pygame.draw.rect(self.ecran, (112, 94, 53), rectangle)
                    for k in range(3):
                        px = rectangle.x + (x * 17 + y * 11 + k * 19) % TAILLE_CASE
                        py = rectangle.y + (x * 7 + y * 23 + k * 13) % TAILLE_CASE
                        self.ecran.set_at(
                            (max(0, min(LARGEUR - 1, px)), max(0, min(HAUTEUR - 1, py))),
                            (143, 122, 72),
                        )

    def dessiner_elements_interactifs(self, modele):
        puls = math.sin(modele.temps_jeu * 6)

        for t in modele.turbos:
            sx, sy = self.position_ecran(modele, t)
            r = int(18 + puls * 2)
            pygame.draw.circle(self.ecran, (90, 40, 10), (sx, sy), r)
            pygame.draw.circle(self.ecran, TURBO_COUL, (sx, sy), r, 3)
            texte = self.polices["petite"].render(">>", True, TURBO_COUL)
            self.ecran.blit(texte, texte.get_rect(center=(sx, sy)))

        for pos, col in ((modele.portail_a, PORTAIL_A), (modele.portail_b, PORTAIL_B)):
            sx, sy = self.position_ecran(modele, pos)
            r = int(20 + puls * 3)
            pygame.draw.circle(self.ecran, (30, 15, 50), (sx, sy), r)
            pygame.draw.circle(self.ecran, col, (sx, sy), r, 4)
            pygame.draw.circle(self.ecran, BLANC, (sx, sy), max(4, r // 3), 2)

        for g in modele.gemmes:
            sx, sy = self.position_ecran(modele, g)
            decal_y = int(puls * 4)
            pts = [
                (sx, sy - 12 + decal_y),
                (sx + 10, sy + decal_y),
                (sx, sy + 12 + decal_y),
                (sx - 10, sy + decal_y),
            ]
            pygame.draw.polygon(self.ecran, OR, pts)
            pygame.draw.polygon(self.ecran, BLANC, pts, 2)

    def dessiner_sortie(self, modele):
        x, y = self.position_ecran(modele, modele.position_sortie)
        rayon_puls = int(24 + math.sin(modele.temps_jeu * 5) * 3)
        pygame.draw.circle(self.ecran, (20, 70, 35), (x, y), rayon_puls)
        pygame.draw.circle(self.ecran, VERT, (x, y), rayon_puls, 4)
        etiquette = self.polices["normale"].render("SORTIE", True, VERT)
        self.ecran.blit(etiquette, etiquette.get_rect(center=(x, y - 40)))

    def dessiner_trainee_et_particules(self, modele):
        for i, p in enumerate(modele.trainee):
            sx, sy = self.position_ecran(modele, p)
            rayon = max(3, int(12 * (i + 1) / max(1, len(modele.trainee))))
            coul = TURBO_COUL if modele.chrono_turbo > 0 else COULEUR_BOULE
            pygame.draw.circle(self.ecran, coul, (sx, sy), rayon)

        for pt in modele.particules:
            sx, sy = self.position_ecran(modele, pt["pos"])
            pygame.draw.circle(self.ecran, pt["couleur"], (sx, sy), pt["rayon"])

    def dessiner_boule(self, modele):
        x, y = self.position_ecran(modele, modele.joueur)
        coul = TURBO_COUL if modele.chrono_turbo > 0 else COULEUR_BOULE
        pygame.draw.circle(self.ecran, (12, 10, 8), (x, y + 2), 18)
        pygame.draw.circle(self.ecran, coul, (x, y), 15)
        pygame.draw.circle(self.ecran, REFLET_BOULE, (x - 5, y - 5), 5)

    def dessiner_eclairage(self, modele):
        obscurite = pygame.Surface((LARGEUR, HAUTEUR), pygame.SRCALPHA)
        obscurite.fill((0, 0, 0, 120))
        jx, jy = self.position_ecran(modele, modele.joueur)
        rayon_max = 290 if modele.chrono_turbo > 0 else 250
        for rayon in range(rayon_max, 0, -6):
            transparence = int(120 * (1 - rayon / rayon_max) ** 1.5)
            pygame.draw.circle(obscurite, (0, 0, 0, transparence), (jx, jy), rayon)
        self.ecran.blit(obscurite, (0, 0))

    def dessiner_minicarte(self, modele):
        taille = 155
        surface_carte = pygame.Surface((taille, taille))
        surface_carte.fill((15, 13, 9))
        echelle = taille / COLONNES

        for y in range(LIGNES):
            for x in range(COLONNES):
                if modele.labyrinthe[y][x] == 0:
                    pygame.draw.rect(
                        surface_carte,
                        (150, 132, 83),
                        (int(x * echelle), int(y * echelle), 3, 3),
                    )

        for g in modele.gemmes:
            pygame.draw.circle(
                surface_carte,
                OR,
                (int(g.x / TAILLE_CASE * echelle), int(g.y / TAILLE_CASE * echelle)),
                2,
            )

        pygame.draw.circle(
            surface_carte,
            PORTAIL_A,
            (int(modele.portail_a.x / TAILLE_CASE * echelle), int(modele.portail_a.y / TAILLE_CASE * echelle)),
            3,
        )
        pygame.draw.circle(
            surface_carte,
            PORTAIL_B,
            (int(modele.portail_b.x / TAILLE_CASE * echelle), int(modele.portail_b.y / TAILLE_CASE * echelle)),
            3,
        )

        pygame.draw.circle(
            surface_carte,
            COULEUR_BOULE,
            (int(modele.joueur.x / TAILLE_CASE * echelle), int(modele.joueur.y / TAILLE_CASE * echelle)),
            3,
        )
        pygame.draw.circle(
            surface_carte,
            VERT,
            (int((COLONNES - 2) * echelle), int((LIGNES - 2) * echelle)),
            3,
        )

        self.ecran.blit(surface_carte, (LARGEUR - taille - 18, 18))
        pygame.draw.rect(self.ecran, JAUNE, (LARGEUR - taille - 18, 18, taille, taille), 2)

    def dessiner_interface(self, modele):
        boite = pygame.Rect(16, 16, 390, 118)
        pygame.draw.rect(self.ecran, (15, 13, 9), boite)
        pygame.draw.rect(self.ecran, JAUNE, boite, 2)

        self.ecran.blit(
            self.polices["normale"].render(
                f"GEMMES : {modele.score}/{NB_GEMMES}   |   TEMPS : {int(modele.temps_jeu)}s",
                True,
                OR,
            ),
            (28, 26),
        )
        turbo_txt = (
            f"TURBO : {modele.chrono_turbo:.1f}s !"
            if modele.chrono_turbo > 0
            else "SHIFT : COURIR  |  R : NOUVEAU"
        )
        turbo_coul = TURBO_COUL if modele.chrono_turbo > 0 else BLANC
        self.ecran.blit(self.polices["petite"].render(turbo_txt, True, turbo_coul), (28, 58))
        self.ecran.blit(
            self.polices["petite"].render("FLECHES / ZQSD  |  PORTAILS = TELEPORTATION", True, JAUNE),
            (28, 86),
        )

    def dessiner_ecran_victoire(self, modele):
        voile = pygame.Surface((LARGEUR, HAUTEUR), pygame.SRCALPHA)
        voile.fill((5, 15, 10, 210))
        self.ecran.blit(voile, (0, 0))

        titre = self.polices["grande"].render("BRAVO ! TU AS TROUVE LA SORTIE !", True, VERT)
        self.ecran.blit(titre, titre.get_rect(center=(LARGEUR // 2, HAUTEUR // 2 - 55)))

        bilan = self.polices["normale"].render(
            f"Gemmes : {modele.score}/{NB_GEMMES}   |   Temps : {int(modele.temps_jeu)} secondes",
            True,
            OR,
        )
        self.ecran.blit(bilan, bilan.get_rect(center=(LARGEUR // 2, HAUTEUR // 2 + 5)))

        sous_titre = self.polices["normale"].render("Appuie sur R pour un nouveau labyrinthe", True, BLANC)
        self.ecran.blit(sous_titre, sous_titre.get_rect(center=(LARGEUR // 2, HAUTEUR // 2 + 55)))

    def tout_dessiner(self, modele):
        self.ecran.fill(NOIR)
        self.dessiner_monde(modele)
        self.dessiner_elements_interactifs(modele)
        self.dessiner_sortie(modele)
        self.dessiner_trainee_et_particules(modele)
        self.dessiner_boule(modele)
        self.dessiner_eclairage(modele)
        self.dessiner_minicarte(modele)
        self.dessiner_interface(modele)
        if modele.gagne:
            self.dessiner_ecran_victoire(modele)