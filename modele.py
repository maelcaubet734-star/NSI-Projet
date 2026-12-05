import math
import random
import pygame
from parametres import (
    COLONNES,
    LIGNES,
    TAILLE_CASE,
    LARGEUR,
    HAUTEUR,
    NB_GEMMES,
    GEMMES_REQUISES,
    NB_TURBOS,
    NB_SENTINELLES,
    NB_PIEGES,
    DUREE_TURBO,
    COOLDOWN_PORTAIL,
    COOLDOWN_DASH,
    DUREE_DASH,
    OR,
    OR_CLAIR,
    TURBO_COUL,
    PORTAIL_A,
    PORTAIL_B,
    VERT,
    ROUGE,
    COULEUR_BOULE,
    BLANC,
)


class ModeleLabyrinthe:
    def __init__(self, audio):
        self.audio = audio
        self.labyrinthe = [[1 for _ in range(COLONNES)] for _ in range(LIGNES)]
        self.decouvert = [[False for _ in range(COLONNES)] for _ in range(LIGNES)]
        self.reinitialiser()

    def generer_labyrinthe(self):
        for y in range(LIGNES):
            for x in range(COLONNES):
                self.labyrinthe[y][x] = 1
                self.decouvert[y][x] = False

        pile = [(1, 1)]
        self.labyrinthe[1][1] = 0
        while pile:
            x, y = pile[-1]
            directions = [(0, -2), (0, 2), (-2, 0), (2, 0)]
            random.shuffle(directions)
            for dx, dy in directions:
                nx, ny = x + dx, y + dy
                if 1 <= nx < COLONNES - 1 and 1 <= ny < LIGNES - 1 and self.labyrinthe[ny][nx] == 1:
                    self.labyrinthe[y + dy // 2][x + dx // 2] = 0
                    self.labyrinthe[ny][nx] = 0
                    pile.append((nx, ny))
                    break
            else:
                pile.pop()

        # Ouvertures supplémentaires pour créer des boucles et esquiver les sentinelles
        for _ in range(130):
            x = random.randint(2, COLONNES - 3)
            y = random.randint(2, LIGNES - 3)
            if self.labyrinthe[y][x] == 1:
                voisins = sum(
                    1 for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                    if self.labyrinthe[y + dy][x + dx] == 0
                )
                if voisins >= 2 and random.random() < 0.6:
                    self.labyrinthe[y][x] = 0

        self.labyrinthe[LIGNES - 2][COLONNES - 2] = 0

    def cases_libres(self, distance_min_depart=3):
        libres = []
        for y in range(1, LIGNES - 1):
            for x in range(1, COLONNES - 1):
                if self.labyrinthe[y][x] == 0:
                    if abs(x - 1) + abs(y - 1) < distance_min_depart:
                        continue
                    if x == COLONNES - 2 and y == LIGNES - 2:
                        continue
                    libres.append((x, y))
        return libres

    def reinitialiser(self):
        self.generer_labyrinthe()
        self.joueur = pygame.Vector2(TAILLE_CASE * 1.5, TAILLE_CASE * 1.5)
        self.velocite = pygame.Vector2(0, 0)
        self.dernier_dir = pygame.Vector2(1, 0)
        self.camera = pygame.Vector2(0, 0)
        self.position_sortie = pygame.Vector2(
            (COLONNES - 2) * TAILLE_CASE + TAILLE_CASE / 2,
            (LIGNES - 2) * TAILLE_CASE + TAILLE_CASE / 2,
        )

        self.gagne = False
        self.gemmes_ramassees = 0
        self.points = 0
        self.combo = 0
        self.chrono_combo = 0.0
        self.sortie_ouverte = False

        self.temps_jeu = 0.0
        self.chrono_turbo = 0.0
        self.cooldown_portail = 0.0
        self.chrono_dash = 0.0
        self.cooldown_dash = 0.0
        self.invulnerable = 0.0
        self.secousse = 0.0

        self.trainee = []
        self.particules = []
        self.ondes = []
        self.textes_flottants = []

        libres = self.cases_libres(distance_min_depart=4)
        random.shuffle(libres)

        idx = 0
        self.gemmes = [
            pygame.Vector2(cx * TAILLE_CASE + TAILLE_CASE / 2, cy * TAILLE_CASE + TAILLE_CASE / 2)
            for cx, cy in libres[idx : idx + NB_GEMMES]
        ]
        idx += NB_GEMMES

        self.turbos = [
            pygame.Vector2(cx * TAILLE_CASE + TAILLE_CASE / 2, cy * TAILLE_CASE + TAILLE_CASE / 2)
            for cx, cy in libres[idx : idx + NB_TURBOS]
        ]
        idx += NB_TURBOS

        pa, pb = libres[idx], libres[idx + 1]
        idx += 2
        self.portail_a = pygame.Vector2(pa[0] * TAILLE_CASE + TAILLE_CASE / 2, pa[1] * TAILLE_CASE + TAILLE_CASE / 2)
        self.portail_b = pygame.Vector2(pb[0] * TAILLE_CASE + TAILLE_CASE / 2, pb[1] * TAILLE_CASE + TAILLE_CASE / 2)

        # Création des sentinelles patrouilleuses
        self.sentinelles = []
        for cx, cy in libres[idx : idx + NB_SENTINELLES]:
            dirs = [(1, 0), (-1, 0), (0, 1), (0, -1)]
            random.shuffle(dirs)
            dx, dy = dirs[0]
            for d in dirs:
                if self.labyrinthe[cy + d[1]][cx + d[0]] == 0:
                    dx, dy = d
                    break
            self.sentinelles.append({
                "pos": pygame.Vector2(cx * TAILLE_CASE + TAILLE_CASE / 2, cy * TAILLE_CASE + TAILLE_CASE / 2),
                "dir": pygame.Vector2(dx, dy),
                "vitesse": random.uniform(115, 155),
                "phase": random.uniform(0, 6.28),
            })
        idx += NB_SENTINELLES

        # Pièges à piques temporisés
        self.pieges = []
        for cx, cy in libres[idx : idx + NB_PIEGES]:
            self.pieges.append({
                "pos": pygame.Vector2(cx * TAILLE_CASE + TAILLE_CASE / 2, cy * TAILLE_CASE + TAILLE_CASE / 2),
                "decalage": random.uniform(0, 3.0),
            })

        self.reveler_autour_joueur()

    def reveler_autour_joueur(self):
        cx = int(self.joueur.x // TAILLE_CASE)
        cy = int(self.joueur.y // TAILLE_CASE)
        rayon_vue = 4
        for y in range(max(0, cy - rayon_vue), min(LIGNES, cy + rayon_vue + 1)):
            for x in range(max(0, cx - rayon_vue), min(COLONNES, cx + rayon_vue + 1)):
                if (x - cx) ** 2 + (y - cy) ** 2 <= rayon_vue ** 2:
                    self.decouvert[y][x] = True

    def peut_bouger(self, x, y, rayon=15):
        for px, py in (
            (x - rayon, y - rayon),
            (x + rayon, y - rayon),
            (x - rayon, y + rayon),
            (x + rayon, y + rayon),
        ):
            cx, cy = int(px // TAILLE_CASE), int(py // TAILLE_CASE)
            if not (0 <= cx < COLONNES and 0 <= cy < LIGNES) or self.labyrinthe[cy][cx] == 1:
                return False
        return True

    def deplacer_avec_glissement(self, dx, dy):
        # Déplacement X avec aide au contournement d'angle (Corner Sliding)
        if dx != 0:
            if self.peut_bouger(self.joueur.x + dx, self.joueur.y):
                self.joueur.x += dx
            else:
                for offset in range(1, 16):
                    if self.peut_bouger(self.joueur.x + dx, self.joueur.y - offset):
                        self.joueur.y -= min(abs(dx), offset)
                        break
                    if self.peut_bouger(self.joueur.x + dx, self.joueur.y + offset):
                        self.joueur.y += min(abs(dx), offset)
                        break

        # Déplacement Y avec aide au contournement d'angle
        if dy != 0:
            if self.peut_bouger(self.joueur.x, self.joueur.y + dy):
                self.joueur.y += dy
            else:
                for offset in range(1, 16):
                    if self.peut_bouger(self.joueur.x - offset, self.joueur.y + dy):
                        self.joueur.x -= min(abs(dy), offset)
                        break
                    if self.peut_bouger(self.joueur.x + offset, self.joueur.y + dy):
                        self.joueur.x += min(abs(dy), offset)
                        break

    def declencher_dash(self):
        if self.gagne or self.cooldown_dash > 0:
            return
        self.chrono_dash = DUREE_DASH
        self.cooldown_dash = COOLDOWN_DASH
        self.invulnerable = max(self.invulnerable, DUREE_DASH + 0.1)
        self.secousse = 0.15
        self.ajouter_particules(self.joueur, COULEUR_BOULE, 20, vitesse_max=280)
        self.ajouter_onde(self.joueur, COULEUR_BOULE, 55)
        self.audio.jouer(self.audio.son_dash)

    def ajouter_particules(self, pos, couleur, nombre=16, vitesse_max=220):
        for _ in range(nombre):
            angle = random.uniform(0, 2 * math.pi)
            vitesse = random.uniform(45, vitesse_max)
            self.particules.append({
                "pos": pygame.Vector2(pos.x, pos.y),
                "vel": pygame.Vector2(math.cos(angle) * vitesse, math.sin(angle) * vitesse),
                "vie": random.uniform(0.3, 0.65),
                "vie_max": 0.65,
                "couleur": couleur,
                "rayon": random.randint(3, 6),
            })

    def ajouter_onde(self, pos, couleur, rayon_max=70):
        self.ondes.append({
            "pos": pygame.Vector2(pos.x, pos.y),
            "rayon": 8.0,
            "rayon_max": rayon_max,
            "vie": 0.35,
            "vie_max": 0.35,
            "couleur": couleur,
        })

    def ajouter_texte(self, pos, texte, couleur):
        self.textes_flottants.append({
            "pos": pygame.Vector2(pos.x, pos.y - 16),
            "texte": texte,
            "couleur": couleur,
            "vie": 0.95,
        })

    def subir_choc(self, source_pos):
        if self.invulnerable > 0 or self.chrono_dash > 0:
            return
        self.invulnerable = 1.4
        self.secousse = 0.35
        self.combo = 0
        self.points = max(0, self.points - 150)
        self.ajouter_particules(self.joueur, ROUGE, 26, vitesse_max=260)
        self.ajouter_onde(self.joueur, ROUGE, 80)
        self.ajouter_texte(self.joueur, "-150 !", ROUGE)
        self.audio.jouer(self.audio.son_degat)

        # Petit recul (knockback)
        recul = self.joueur - source_pos
        if recul.length_squared() > 0:
            recul = recul.normalize() * 24
            self.deplacer_avec_glissement(recul.x, recul.y)

    def mettre_a_jour(self, delta_temps, touches):
        if not self.gagne:
            self.temps_jeu += delta_temps
            self.chrono_turbo = max(0.0, self.chrono_turbo - delta_temps)
            self.cooldown_portail = max(0.0, self.cooldown_portail - delta_temps)
            self.chrono_dash = max(0.0, self.chrono_dash - delta_temps)
            self.cooldown_dash = max(0.0, self.cooldown_dash - delta_temps)
            self.invulnerable = max(0.0, self.invulnerable - delta_temps)
            self.secousse = max(0.0, self.secousse - delta_temps)

            if self.chrono_combo > 0:
                self.chrono_combo -= delta_temps
                if self.chrono_combo <= 0:
                    self.combo = 0

            # Direction désirée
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
                self.dernier_dir = direction

            if self.chrono_dash > 0:
                vitesse = 680
                mouvement = self.dernier_dir * vitesse * delta_temps
            else:
                vitesse_base = 300 if (touches[pygame.K_LSHIFT] or touches[pygame.K_RSHIFT]) else 210
                vitesse = vitesse_base * (1.42 if self.chrono_turbo > 0 else 1.0)
                mouvement = direction * vitesse * delta_temps

            # Inertie douce pour le ressenti
            cible_vel = mouvement / max(0.0001, delta_temps)
            self.velocite += (cible_vel - self.velocite) * min(1.0, delta_temps * 18)

            self.deplacer_avec_glissement(mouvement.x, mouvement.y)
            self.reveler_autour_joueur()

            # Traînée
            if self.velocite.length() > 40:
                self.trainee.append(pygame.Vector2(self.joueur.x, self.joueur.y))
                limite_trainee = 18 if (self.chrono_dash > 0 or self.chrono_turbo > 0) else 12
                while len(self.trainee) > limite_trainee:
                    self.trainee.pop(0)
            elif self.trainee:
                self.trainee.pop(0)

            # Ramassage des gemmes
            for g in self.gemmes[:]:
                if self.joueur.distance_to(g) < 30:
                    self.gemmes.remove(g)
                    self.gemmes_ramassees += 1
                    self.combo += 1
                    self.chrono_combo = 4.5
                    gain = 100 * self.combo
                    self.points += gain
                    self.secousse = 0.08
                    self.ajouter_particules(g, OR, 16)
                    self.ajouter_onde(g, OR_CLAIR, 50)
                    label = f"+{gain}" if self.combo == 1 else f"+{gain} (x{self.combo}!)"
                    self.ajouter_texte(g, label, OR_CLAIR)
                    self.audio.jouer_gemme(self.combo)

                    if not self.sortie_ouverte and self.gemmes_ramassees >= GEMMES_REQUISES:
                        self.sortie_ouverte = True
                        self.secousse = 0.3
                        self.ajouter_onde(self.joueur, VERT, 110)
                        self.ajouter_texte(self.joueur, "SORTIE OUVERTE !", VERT)
                        self.audio.jouer(self.audio.son_ouverture)

            # Pads Turbo
            for t in self.turbos:
                if self.joueur.distance_to(t) < 28 and self.chrono_turbo < 2.6:
                    self.chrono_turbo = DUREE_TURBO
                    self.secousse = 0.12
                    self.ajouter_particules(t, TURBO_COUL, 18)
                    self.ajouter_onde(t, TURBO_COUL, 60)
                    self.ajouter_texte(t, "TURBO !", TURBO_COUL)
                    self.audio.jouer(self.audio.son_turbo)

            # Portails de téléportation
            if self.cooldown_portail <= 0:
                if self.joueur.distance_to(self.portail_a) < 26:
                    self.ajouter_particules(self.portail_a, PORTAIL_A, 22)
                    self.ajouter_onde(self.portail_a, PORTAIL_A, 75)
                    self.joueur = pygame.Vector2(self.portail_b.x, self.portail_b.y)
                    self.ajouter_particules(self.portail_b, PORTAIL_B, 22)
                    self.ajouter_onde(self.portail_b, PORTAIL_B, 75)
                    self.cooldown_portail = COOLDOWN_PORTAIL
                    self.secousse = 0.18
                    self.reveler_autour_joueur()
                    self.audio.jouer(self.audio.son_portail)
                elif self.joueur.distance_to(self.portail_b) < 26:
                    self.ajouter_particules(self.portail_b, PORTAIL_B, 22)
                    self.ajouter_onde(self.portail_b, PORTAIL_B, 75)
                    self.joueur = pygame.Vector2(self.portail_a.x, self.portail_a.y)
                    self.ajouter_particules(self.portail_a, PORTAIL_A, 22)
                    self.ajouter_onde(self.portail_a, PORTAIL_A, 75)
                    self.cooldown_portail = COOLDOWN_PORTAIL
                    self.secousse = 0.18
                    self.reveler_autour_joueur()
                    self.audio.jouer(self.audio.son_portail)

            # Mise à jour des sentinelles
            for s in self.sentinelles:
                prochaine = s["pos"] + s["dir"] * s["vitesse"] * delta_temps
                if self.peut_bouger(prochaine.x, prochaine.y, rayon=16):
                    s["pos"] = prochaine
                else:
                    # Choix d'une nouvelle direction libre
                    cx = int(s["pos"].x // TAILLE_CASE)
                    cy = int(s["pos"].y // TAILLE_CASE)
                    s["pos"] = pygame.Vector2(cx * TAILLE_CASE + TAILLE_CASE / 2, cy * TAILLE_CASE + TAILLE_CASE / 2)
                    options = []
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        if 0 <= cx + dx < COLONNES and 0 <= cy + dy < LIGNES:
                            if self.labyrinthe[cy + dy][cx + dx] == 0:
                                options.append(pygame.Vector2(dx, dy))
                    if options:
                        sans_demi_tour = [d for d in options if d != -s["dir"]]
                        s["dir"] = random.choice(sans_demi_tour if sans_demi_tour else options)

                if self.joueur.distance_to(s["pos"]) < 28:
                    self.subir_choc(s["pos"])

            # Pièges au sol (actifs 1.2s toutes les 3.2s)
            for p in self.pieges:
                cycle = (self.temps_jeu + p["decalage"]) % 3.2
                p["actif"] = cycle > 2.0
                if p["actif"] and self.joueur.distance_to(p["pos"]) < 24:
                    self.subir_choc(p["pos"])

            # Caméra avec anticipation légère (Look-ahead)
            anticipation = self.velocite * 0.14
            cible_x = self.joueur.x + anticipation.x - LARGEUR / 2
            cible_y = self.joueur.y + anticipation.y - HAUTEUR / 2
            self.camera.x += (cible_x - self.camera.x) * min(1, delta_temps * 7)
            self.camera.y += (cible_y - self.camera.y) * min(1, delta_temps * 7)
            self.camera.x = max(0, min(self.camera.x, COLONNES * TAILLE_CASE - LARGEUR))
            self.camera.y = max(0, min(self.camera.y, LIGNES * TAILLE_CASE - HAUTEUR))

            # Vérification de la sortie
            if self.joueur.distance_to(self.position_sortie) < 34:
                if self.sortie_ouverte:
                    self.gagne = True
                    bonus_temps = max(0, int(1500 - self.temps_jeu * 10))
                    self.points += bonus_temps
                    self.secousse = 0.4
                    self.ajouter_particules(self.position_sortie, VERT, 50, vitesse_max=320)
                    self.ajouter_onde(self.position_sortie, VERT, 140)
                    self.audio.declencher_victoire()
                elif int(self.temps_jeu * 2) % 2 == 0 and len(self.textes_flottants) == 0:
                    manque = GEMMES_REQUISES - self.gemmes_ramassees
                    self.ajouter_texte(self.position_sortie, f"Encore {manque} gemme(s) !", BLANC)

        # Mise à jour des effets visuels
        for pt in self.particules[:]:
            pt["pos"] += pt["vel"] * delta_temps
            pt["vel"] *= 0.94
            pt["vie"] -= delta_temps
            if pt["vie"] <= 0:
                self.particules.remove(pt)

        for onde in self.ondes[:]:
            onde["vie"] -= delta_temps
            prog = 1.0 - max(0.0, onde["vie"] / onde["vie_max"])
            onde["rayon"] = 8 + (onde["rayon_max"] - 8) * (1 - (1 - prog) ** 2)
            if onde["vie"] <= 0:
                self.ondes.remove(onde)

        for txt in self.textes_flottants[:]:
            txt["pos"].y -= 36 * delta_temps
            txt["vie"] -= delta_temps
            if txt["vie"] <= 0:
                self.textes_flottants.remove(txt)
