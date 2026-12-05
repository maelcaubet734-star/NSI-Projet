import math
import random
import pygame
from parametres import (
    LARGEUR,
    HAUTEUR,
    TAILLE_CASE,
    COLONNES,
    LIGNES,
    GEMMES_REQUISES,
    COOLDOWN_DASH,
    FOND_SOL,
    SOL_ALT,
    JOINT_SOL,
    MUR_DESSUS,
    MUR_FACE,
    MUR_BORD,
    OMBRE_MUR,
    JAUNE,
    OR,
    OR_CLAIR,
    BLANC,
    VERT,
    ROUGE,
    TURBO_COUL,
    PORTAIL_A,
    PORTAIL_B,
    COULEUR_BOULE,
    REFLET_BOULE,
    NOIR,
)


def creer_tuile_mur(taille, variante=0):
    surf = pygame.Surface((taille, taille))
    surf.fill(MUR_DESSUS)

    hauteur_face = 14
    pygame.draw.rect(surf, MUR_FACE, (0, taille - hauteur_face, taille, hauteur_face))

    rng = random.Random(42 + variante)
    for _ in range(3):
        rx = rng.randint(6, taille - 18)
        ry = rng.randint(6, taille - hauteur_face - 14)
        rw = rng.randint(8, 14)
        rh = rng.randint(6, 10)
        pygame.draw.rect(surf, (96, 92, 128), (rx, ry, rw, rh), 1)

    pygame.draw.line(surf, MUR_BORD, (0, 0), (taille - 1, 0), 2)
    pygame.draw.line(surf, MUR_BORD, (0, taille - hauteur_face), (taille - 1, taille - hauteur_face), 2)
    pygame.draw.line(surf, (38, 35, 54), (0, taille - 1), (taille - 1, taille - 1), 2)
    return surf


def creer_tuile_sol(taille, variante=0):
    surf = pygame.Surface((taille, taille))
    surf.fill(SOL_ALT if variante % 2 == 0 else FOND_SOL)
    pygame.draw.rect(surf, JOINT_SOL, (0, 0, taille, taille), 1)
    if variante == 0:
        pygame.draw.circle(surf, JOINT_SOL, (taille // 2, taille // 2), 2)
    return surf


def creer_halo(rayon, couleur, alpha_max=90):
    diametre = rayon * 2
    surf = pygame.Surface((diametre, diametre), pygame.SRCALPHA)
    for r in range(rayon, 0, -3):
        alpha = int(alpha_max * ((1 - r / rayon) ** 2))
        pygame.draw.circle(surf, (*couleur, alpha), (rayon, rayon), r)
    return surf


class RenduLabyrinthe:
    def __init__(self, ecran, polices):
        self.ecran = ecran
        self.polices = polices
        self.tuiles_mur = [creer_tuile_mur(TAILLE_CASE, i) for i in range(4)]
        self.tuiles_sol = [creer_tuile_sol(TAILLE_CASE, i) for i in range(4)]

        self.halo_or = creer_halo(48, OR, 75)
        self.halo_turbo = creer_halo(56, TURBO_COUL, 85)
        self.halo_pa = creer_halo(64, PORTAIL_A, 95)
        self.halo_pb = creer_halo(64, PORTAIL_B, 95)
        self.halo_vert = creer_halo(75, VERT, 95)
        self.halo_rouge = creer_halo(55, ROUGE, 85)

        self.masque_lumiere = self._creer_masque_lumiere(340)

    def _creer_masque_lumiere(self, rayon_max):
        taille = rayon_max * 2
        surf = pygame.Surface((taille, taille), pygame.SRCALPHA)
        for r in range(rayon_max, 0, -4):
            alpha = int(175 * ((r / rayon_max) ** 1.7))
            pygame.draw.circle(surf, (8, 7, 14, alpha), (rayon_max, rayon_max), r)
        return surf

    def decalage_cam(self, modele):
        ox, oy = modele.camera.x, modele.camera.y
        if modele.secousse > 0:
            intensite = modele.secousse * 22
            ox += random.uniform(-intensite, intensite)
            oy += random.uniform(-intensite, intensite)
        return ox, oy

    def position_ecran(self, cam_x, cam_y, pos):
        return int(pos.x - cam_x), int(pos.y - cam_y)

    def dessiner_monde(self, modele, cam_x, cam_y):
        debut_x = max(0, int(cam_x // TAILLE_CASE))
        debut_y = max(0, int(cam_y // TAILLE_CASE))
        fin_x = min(COLONNES, debut_x + LARGEUR // TAILLE_CASE + 3)
        fin_y = min(LIGNES, debut_y + HAUTEUR // TAILLE_CASE + 3)

        for y in range(debut_y, fin_y):
            for x in range(debut_x, fin_x):
                if modele.labyrinthe[y][x] == 0:
                    rx = int(x * TAILLE_CASE - cam_x)
                    ry = int(y * TAILLE_CASE - cam_y)
                    self.ecran.blit(self.tuiles_sol[(x + y) % 4], (rx, ry))
                    if y > 0 and modele.labyrinthe[y - 1][x] == 1:
                        pygame.draw.rect(self.ecran, OMBRE_MUR, (rx, ry, TAILLE_CASE, 14))

        for y in range(debut_y, fin_y):
            for x in range(debut_x, fin_x):
                if modele.labyrinthe[y][x] == 1:
                    rx = int(x * TAILLE_CASE - cam_x)
                    ry = int(y * TAILLE_CASE - cam_y)
                    self.ecran.blit(self.tuiles_mur[(x * 3 + y * 5) % 4], (rx, ry))

    def dessiner_elements_interactifs(self, modele, cam_x, cam_y):
        t = modele.temps_jeu
        puls = math.sin(t * 6)

        for p in modele.pieges:
            sx, sy = self.position_ecran(cam_x, cam_y, p["pos"])
            pygame.draw.rect(self.ecran, (30, 26, 40), (sx - 18, sy - 18, 36, 36), border_radius=6)
            pygame.draw.rect(self.ecran, (70, 62, 90), (sx - 18, sy - 18, 36, 36), 2, border_radius=6)
            if p.get("actif", False):
                self.ecran.blit(self.halo_rouge, (sx - 55, sy - 55))
                for dx in (-9, 0, 9):
                    for dy in (-9, 0, 9):
                        pygame.draw.circle(self.ecran, ROUGE, (sx + dx, sy + dy), 3)
                        pygame.draw.circle(self.ecran, BLANC, (sx + dx, sy + dy), 1)
            else:
                for dx in (-9, 0, 9):
                    for dy in (-9, 0, 9):
                        pygame.draw.circle(self.ecran, (95, 55, 65), (sx + dx, sy + dy), 2)

        for tb in modele.turbos:
            sx, sy = self.position_ecran(cam_x, cam_y, tb)
            self.ecran.blit(self.halo_turbo, (sx - 56, sy - 56))
            r = int(19 + puls * 2)
            pygame.draw.circle(self.ecran, (65, 30, 12), (sx, sy), r)
            pygame.draw.circle(self.ecran, TURBO_COUL, (sx, sy), r, 3)
            decal = int((t * 16) % 8) - 4
            texte = self.polices["petite"].render(">>", True, OR_CLAIR)
            self.ecran.blit(texte, texte.get_rect(center=(sx + decal, sy)))

        for pos, col, halo, sens in (
            (modele.portail_a, PORTAIL_A, self.halo_pa, 1),
            (modele.portail_b, PORTAIL_B, self.halo_pb, -1),
        ):
            sx, sy = self.position_ecran(cam_x, cam_y, pos)
            self.ecran.blit(halo, (sx - 64, sy - 64))
            r = int(22 + puls * 2.5)
            pygame.draw.circle(self.ecran, (22, 14, 38), (sx, sy), r)
            pygame.draw.circle(self.ecran, col, (sx, sy), r, 3)
            for k in range(3):
                ang = t * 3.5 * sens + k * (2 * math.pi / 3)
                ox = sx + int(math.cos(ang) * (r * 0.55))
                oy = sy + int(math.sin(ang) * (r * 0.55))
                pygame.draw.circle(self.ecran, BLANC, (ox, oy), 3)

        for idx, g in enumerate(modele.gemmes):
            sx, sy = self.position_ecran(cam_x, cam_y, g)
            self.ecran.blit(self.halo_or, (sx - 48, sy - 48))
            decal_y = int(math.sin(t * 5 + idx) * 4)
            largeur_rot = max(3, int(abs(math.cos(t * 3.5 + idx)) * 11))
            pts = [
                (sx, sy - 13 + decal_y),
                (sx + largeur_rot, sy + decal_y),
                (sx, sy + 13 + decal_y),
                (sx - largeur_rot, sy + decal_y),
            ]
            pygame.draw.polygon(self.ecran, OR, pts)
            pygame.draw.polygon(self.ecran, OR_CLAIR, pts, 2)

    def dessiner_sentinelles(self, modele, cam_x, cam_y):
        for s in modele.sentinelles:
            sx, sy = self.position_ecran(cam_x, cam_y, s["pos"])
            self.ecran.blit(self.halo_rouge, (sx - 55, sy - 55))

            ang = math.atan2(s["dir"].y, s["dir"].x)
            p1 = (sx, sy)
            p2 = (sx + int(math.cos(ang - 0.35) * 58), sy + int(math.sin(ang - 0.35) * 58))
            p3 = (sx + int(math.cos(ang + 0.35) * 58), sy + int(math.sin(ang + 0.35) * 58))
            cone = pygame.Surface((LARGEUR, HAUTEUR), pygame.SRCALPHA)
            pygame.draw.polygon(cone, (*ROUGE, 38), [p1, p2, p3])
            self.ecran.blit(cone, (0, 0))

            puls = math.sin(modele.temps_jeu * 9 + s["phase"]) * 2
            pygame.draw.circle(self.ecran, (45, 14, 22), (sx, sy), int(16 + puls))
            pygame.draw.circle(self.ecran, ROUGE, (sx, sy), int(14 + puls), 3)
            oeil_x = sx + int(s["dir"].x * 5)
            oeil_y = sy + int(s["dir"].y * 5)
            pygame.draw.circle(self.ecran, OR_CLAIR, (oeil_x, oeil_y), 4)

    def dessiner_sortie(self, modele, cam_x, cam_y):
        x, y = self.position_ecran(cam_x, cam_y, modele.position_sortie)
        if modele.sortie_ouverte:
            self.ecran.blit(self.halo_vert, (x - 75, y - 75))
            rayon_puls = int(26 + math.sin(modele.temps_jeu * 6) * 3)
            pygame.draw.circle(self.ecran, (18, 65, 38), (x, y), rayon_puls)
            pygame.draw.circle(self.ecran, VERT, (x, y), rayon_puls, 4)
            etiquette = self.polices["normale"].render("SORTIE OUVERTE", True, VERT)
        else:
            rayon_puls = 24
            pygame.draw.circle(self.ecran, (45, 42, 58), (x, y), rayon_puls)
            pygame.draw.circle(self.ecran, (130, 125, 155), (x, y), rayon_puls, 3)
            etiquette = self.polices["petite"].render(
                f"VERROUILLE ({modele.gemmes_ramassees}/{GEMMES_REQUISES})", True, JAUNE
            )
        self.ecran.blit(etiquette, etiquette.get_rect(center=(x, y - 42)))

    def dessiner_effets(self, modele, cam_x, cam_y):
        for onde in modele.ondes:
            sx, sy = self.position_ecran(cam_x, cam_y, onde["pos"])
            pygame.draw.circle(self.ecran, onde["couleur"], (sx, sy), int(onde["rayon"]), 2)

        for i, p in enumerate(modele.trainee):
            sx, sy = self.position_ecran(cam_x, cam_y, p)
            ratio = (i + 1) / max(1, len(modele.trainee))
            rayon = max(2, int(13 * ratio))
            coul = (
                OR_CLAIR
                if modele.chrono_dash > 0
                else (TURBO_COUL if modele.chrono_turbo > 0 else COULEUR_BOULE)
            )
            pygame.draw.circle(self.ecran, coul, (sx, sy), rayon)

        for pt in modele.particules:
            sx, sy = self.position_ecran(cam_x, cam_y, pt["pos"])
            rayon = max(1, int(pt["rayon"] * (pt["vie"] / pt["vie_max"])))
            pygame.draw.circle(self.ecran, pt["couleur"], (sx, sy), rayon)

    def dessiner_boule(self, modele, cam_x, cam_y):
        if modele.invulnerable > 0 and modele.chrono_dash <= 0 and int(modele.invulnerable * 16) % 2 == 0:
            return

        x, y = self.position_ecran(cam_x, cam_y, modele.joueur)
        coul = (
            BLANC
            if modele.chrono_dash > 0
            else (TURBO_COUL if modele.chrono_turbo > 0 else COULEUR_BOULE)
        )

        pygame.draw.ellipse(self.ecran, (12, 10, 18), (x - 15, y + 8, 30, 10))

        pygame.draw.circle(self.ecran, coul, (x, y), 15)
        pygame.draw.circle(self.ecran, BLANC, (x, y), 15, 2)

        ox = x + int(modele.dernier_dir.x * 5)
        oy = y + int(modele.dernier_dir.y * 5)
        pygame.draw.circle(self.ecran, REFLET_BOULE, (ox, oy), 5)

        if modele.cooldown_dash > 0:
            ratio = 1.0 - (modele.cooldown_dash / COOLDOWN_DASH)
            rect_arc = pygame.Rect(x - 21, y - 21, 42, 42)
            pygame.draw.arc(self.ecran, COULEUR_BOULE, rect_arc, math.pi / 2, math.pi / 2 + ratio * 2 * math.pi, 2)

        if modele.sortie_ouverte:
            vers_sortie = modele.position_sortie - modele.joueur
            if vers_sortie.length() > 90:
                d = vers_sortie.normalize()
                bx = x + int(d.x * 28)
                by = y + int(d.y * 28)
                pygame.draw.circle(self.ecran, VERT, (bx, by), 4)

    def dessiner_eclairage(self, modele, cam_x, cam_y):
        jx, jy = self.position_ecran(cam_x, cam_y, modele.joueur)
        obscurite = pygame.Surface((LARGEUR, HAUTEUR), pygame.SRCALPHA)
        obscurite.fill((8, 7, 14, 175))

        echelle = 1.22 if (modele.chrono_turbo > 0 or modele.chrono_dash > 0) else 1.0
        puls = 1.0 + math.sin(modele.temps_jeu * 4) * 0.03
        taille = int(self.masque_lumiere.get_width() * echelle * puls)
        masque = pygame.transform.smoothscale(self.masque_lumiere, (taille, taille))

        obscurite.blit(
            masque,
            (jx - taille // 2, jy - taille // 2),
            special_flags=pygame.BLEND_RGBA_MIN,
        )
        self.ecran.blit(obscurite, (0, 0))

    def dessiner_textes_flottants(self, modele, cam_x, cam_y):
        for txt in modele.textes_flottants:
            sx, sy = self.position_ecran(cam_x, cam_y, txt["pos"])
            ombre = self.polices["flottante"].render(txt["texte"], True, NOIR)
            surf = self.polices["flottante"].render(txt["texte"], True, txt["couleur"])
            self.ecran.blit(ombre, ombre.get_rect(center=(sx + 2, sy + 2)))
            self.ecran.blit(surf, surf.get_rect(center=(sx, sy)))

    def dessiner_minicarte(self, modele):
        taille = 164
        surface_carte = pygame.Surface((taille, taille))
        surface_carte.fill((14, 13, 22))
        echelle = taille / COLONNES

        for y in range(LIGNES):
            for x in range(COLONNES):
                if modele.decouvert[y][x] and modele.labyrinthe[y][x] == 0:
                    pygame.draw.rect(
                        surface_carte,
                        (78, 74, 105),
                        (int(x * echelle), int(y * echelle), math.ceil(echelle), math.ceil(echelle)),
                    )

        for g in modele.gemmes:
            gx, gy = int(g.x // TAILLE_CASE), int(g.y // TAILLE_CASE)
            if modele.decouvert[gy][gx]:
                pygame.draw.circle(
                    surface_carte, OR, (int(g.x / TAILLE_CASE * echelle), int(g.y / TAILLE_CASE * echelle)), 2
                )

        sx_carte = int((COLONNES - 2) * echelle + echelle / 2)
        sy_carte = int((LIGNES - 2) * echelle + echelle / 2)
        pygame.draw.circle(surface_carte, VERT if modele.sortie_ouverte else JAUNE, (sx_carte, sy_carte), 3)

        jx_carte = int(modele.joueur.x / TAILLE_CASE * echelle)
        jy_carte = int(modele.joueur.y / TAILLE_CASE * echelle)
        pygame.draw.circle(surface_carte, COULEUR_BOULE, (jx_carte, jy_carte), 3)

        pos_x = LARGEUR - taille - 18
        self.ecran.blit(surface_carte, (pos_x, 18))
        pygame.draw.rect(self.ecran, MUR_BORD, (pos_x, 18, taille, taille), 2)

    def dessiner_interface(self, modele):
        boite = pygame.Surface((430, 118), pygame.SRCALPHA)
        pygame.draw.rect(boite, (14, 13, 22, 215), (0, 0, 430, 118), border_radius=8)
        pygame.draw.rect(boite, MUR_BORD, (0, 0, 430, 118), 2, border_radius=8)
        self.ecran.blit(boite, (16, 16))

        coul_gemmes = VERT if modele.sortie_ouverte else OR
        self.ecran.blit(
            self.polices["normale"].render(
                f"GEMMES : {modele.gemmes_ramassees}/{GEMMES_REQUISES}   |   SCORE : {modele.points}",
                True,
                coul_gemmes,
            ),
            (30, 26),
        )

        if modele.combo > 1 and modele.chrono_combo > 0:
            combo_txt = self.polices["petite"].render(f"COMBO x{modele.combo}", True, OR_CLAIR)
            self.ecran.blit(combo_txt, (30, 56))
            largeur_barre = int(110 * (modele.chrono_combo / 4.5))
            pygame.draw.rect(self.ecran, OR, (125, 60, largeur_barre, 8), border_radius=4)
        else:
            etat_dash = "DASH : PRET (ESPACE)" if modele.cooldown_dash <= 0 else "DASH : RECHARGE..."
            coul_dash = COULEUR_BOULE if modele.cooldown_dash <= 0 else (140, 140, 160)
            self.ecran.blit(self.polices["petite"].render(etat_dash, True, coul_dash), (30, 56))

        self.ecran.blit(
            self.polices["petite"].render(
                f"TEMPS : {int(modele.temps_jeu)}s  |  SHIFT: COURIR  |  R: NOUVEAU", True, BLANC
            ),
            (30, 86),
        )

    def dessiner_ecran_victoire(self, modele):
        voile = pygame.Surface((LARGEUR, HAUTEUR), pygame.SRCALPHA)
        voile.fill((8, 18, 16, 215))
        self.ecran.blit(voile, (0, 0))

        titre = self.polices["grande"].render("LABYRINTHE CONQUIS !", True, VERT)
        self.ecran.blit(titre, titre.get_rect(center=(LARGEUR // 2, HAUTEUR // 2 - 65)))

        bilan = self.polices["normale"].render(
            f"Score final : {modele.points} pts   |   Temps : {int(modele.temps_jeu)}s",
            True,
            OR_CLAIR,
        )
        self.ecran.blit(bilan, bilan.get_rect(center=(LARGEUR // 2, HAUTEUR // 2)))

        sous_titre = self.polices["normale"].render("Appuie sur R pour générer un nouveau défi", True, BLANC)
        self.ecran.blit(sous_titre, sous_titre.get_rect(center=(LARGEUR // 2, HAUTEUR // 2 + 55)))

    def tout_dessiner(self, modele):
        self.ecran.fill(NOIR)
        cam_x, cam_y = self.decalage_cam(modele)
        self.dessiner_monde(modele, cam_x, cam_y)
        self.dessiner_elements_interactifs(modele, cam_x, cam_y)
        self.dessiner_sortie(modele, cam_x, cam_y)
        self.dessiner_sentinelles(modele, cam_x, cam_y)
        self.dessiner_effets(modele, cam_x, cam_y)
        self.dessiner_boule(modele, cam_x, cam_y)
        self.dessiner_eclairage(modele, cam_x, cam_y)
        self.dessiner_textes_flottants(modele, cam_x, cam_y)
        self.dessiner_minicarte(modele)
        self.dessiner_interface(modele)
        if modele.gagne:
            self.dessiner_ecran_victoire(modele)