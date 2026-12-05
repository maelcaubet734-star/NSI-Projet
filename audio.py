import math
import os
import random
import pygame


def creer_bip(frequence, duree_ms, volume=0.25, forme="carre"):
    try:
        if not pygame.mixer.get_init():
            pygame.mixer.init(frequency=22050, size=-16, channels=1)
        nb_echantillons = int(22050 * duree_ms / 1000)
        buf = bytearray()
        for i in range(nb_echantillons):
            t = i / 22050
            enveloppe = 1.0 - (i / nb_echantillons)
            onde = math.sin(2 * math.pi * frequence * t)
            if forme == "carre":
                onde = 1.0 if onde >= 0 else -1.0
            val = int(onde * enveloppe * volume * 32767)
            buf += val.to_bytes(2, byteorder="little", signed=True)
        return pygame.mixer.Sound(buffer=bytes(buf))
    except Exception:
        return None


def creer_fanfare_victoire(volume=0.32):
    """Génère une fanfare de victoire nette qui s'enchaîne après la coupure du fond."""
    try:
        if not pygame.mixer.get_init():
            pygame.mixer.init(frequency=22050, size=-16, channels=1)
        taux = 22050
        notes = [
            (523.25, 0.14),  # C5
            (659.25, 0.14),  # E5
            (783.99, 0.14),  # G5
            (1046.50, 0.45), # C6
        ]
        buf = bytearray()
        for freq, duree in notes:
            nb = int(taux * duree)
            for i in range(nb):
                prog = i / max(1, nb)
                t = i / taux
                attaque = min(1.0, i / (taux * 0.01))
                relache = (1.0 - prog) ** 1.2
                onde = 0.7 * math.sin(2 * math.pi * freq * t) + 0.3 * math.sin(2 * math.pi * freq * 2 * t)
                val = int(onde * attaque * relache * volume * 32767)
                buf += max(-32768, min(32767, val)).to_bytes(2, byteorder="little", signed=True)
        return pygame.mixer.Sound(buffer=bytes(buf))
    except Exception:
        return None


class GestionnaireAudio:
    PISTES_FOND = [
        "Alegend - Infinity (freetouse.com).mp3",
        "Aylex - Rise Up (freetouse.com).mp3",
        "Zambolino - Lux (freetouse.com).mp3",
    ]

    def __init__(self, dossier_sons="sons", volume_musique=0.35):
        notes_combo = [523, 587, 659, 784, 880, 1046, 1175, 1318]
        self.sons_gemme = [creer_bip(f, 120, 0.2, "sinus") for f in notes_combo]
        self.son_gemme = self.sons_gemme[4]
        self.son_turbo = creer_bip(520, 160, 0.22, "carre")
        self.son_dash = creer_bip(240, 110, 0.2, "sinus")
        self.son_portail = creer_bip(660, 220, 0.22, "sinus")
        self.son_degat = creer_bip(180, 220, 0.22, "carre")
        self.son_ouverture = creer_bip(784, 300, 0.22, "sinus")
        self.son_victoire = creer_fanfare_victoire(volume=0.32)

        self.dossier_sons = dossier_sons
        self.volume_musique = volume_musique
        self.pistes = self._trouver_pistes()
        self.index_piste = 0
        self.musique_active = False
        self.victoire_jouee = False

        if self.pistes:
            self.jouer_musique(0)

    def _trouver_pistes(self):
        chemins = []
        for nom in self.PISTES_FOND:
            for candidat in (os.path.join(self.dossier_sons, nom), nom):
                if os.path.isfile(candidat):
                    chemins.append(os.path.abspath(candidat))
                    break
        return chemins

    def jouer_musique(self, index=None):
        if not self.pistes:
            return
        if index is not None:
            self.index_piste = index % len(self.pistes)
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=22050, size=-16, channels=1)
            pygame.mixer.music.load(self.pistes[self.index_piste])
            pygame.mixer.music.set_volume(self.volume_musique)
            pygame.mixer.music.play(-1)
            self.musique_active = True
            self.victoire_jouee = False
        except Exception:
            self.musique_active = False

    def couper_son_fond(self):
        """Coupe immédiatement la musique/son d'ambiance en cours."""
        try:
            if pygame.mixer.get_init():
                pygame.mixer.music.stop()
            self.musique_active = False
        except Exception:
            pass

    def declencher_victoire(self):
        """Coupe le son d'ambiance puis joue le son de victoire."""
        if self.victoire_jouee:
            return
        self.victoire_jouee = True
        self.couper_son_fond()
        self.jouer(self.son_victoire)

    def basculer_ambiance_r(self):
        """Appui sur R : passe à un autre son d'ambiance et le démarre."""
        if not self.pistes:
            return
        suivant = (self.index_piste + 1) % len(self.pistes) if len(self.pistes) > 1 else 0
        self.jouer_musique(suivant)

    def gerer_touche(self, evenement_ou_touche):
        """Permet de réagir facilement à la touche R (pygame.K_r ou 'r')."""
        if evenement_ou_touche in (pygame.K_r, "r", "R"):
            self.basculer_ambiance_r()
            return True
        if getattr(evenement_ou_touche, "type", None) == pygame.KEYDOWN:
            if getattr(evenement_ou_touche, "key", None) == pygame.K_r:
                self.basculer_ambiance_r()
                return True
        return False

    def piste_suivante(self):
        self.basculer_ambiance_r()

    def basculer_musique(self):
        try:
            if pygame.mixer.music.get_busy():
                pygame.mixer.music.pause()
                self.musique_active = False
            else:
                if self.musique_active is False and pygame.mixer.music.get_pos() > 0:
                    pygame.mixer.music.unpause()
                else:
                    self.jouer_musique(self.index_piste)
                self.musique_active = True
        except Exception:
            pass

    def jouer(self, son):
        if son is not None:
            try:
                son.play()
            except Exception:
                pass

    def jouer_gemme(self, combo=1):
        if not self.sons_gemme:
            return
        idx = min(len(self.sons_gemme) - 1, max(0, int(combo) - 1))
        self.jouer(self.sons_gemme[idx])
