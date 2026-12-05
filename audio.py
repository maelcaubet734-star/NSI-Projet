import math
import random
import pygame


def creer_son(frequences, duree_ms, volume=0.2, forme="sinus", bruit=False):
    try:
        if not pygame.mixer.get_init():
            pygame.mixer.init(frequency=22050, size=-16, channels=1)
        taux = 22050
        nb_echantillons = int(taux * duree_ms / 1000)
        buf = bytearray()
        for i in range(nb_echantillons):
            prog = i / nb_echantillons
            t = i / taux
            attaque = min(1.0, i / (taux * 0.01))
            enveloppe = attaque * ((1.0 - prog) ** 1.3)

            idx_freq = min(len(frequences) - 1, int(prog * len(frequences)))
            freq = frequences[idx_freq]

            if bruit:
                onde = random.uniform(-1.0, 1.0)
            else:
                onde = math.sin(2 * math.pi * freq * t)
                if forme == "carre":
                    onde = 0.7 if onde >= 0 else -0.7
                elif forme == "triangle":
                    onde = 2 * abs(2 * (t * freq - math.floor(t * freq + 0.5))) - 1

            val = int(onde * enveloppe * volume * 32767)
            buf += max(-32768, min(32767, val)).to_bytes(2, byteorder="little", signed=True)
        return pygame.mixer.Sound(buffer=bytes(buf))
    except Exception:
        return None


class GestionnaireAudio:
    def __init__(self):
        notes_combo = [523, 587, 659, 784, 880, 1046, 1175, 1318]
        self.sons_gemme = [creer_son([f, f * 1.25], 130, 0.18, "sinus") for f in notes_combo]
        self.son_turbo = creer_son([330, 440, 587, 784], 220, 0.18, "triangle")
        self.son_dash = creer_son([180, 90], 110, 0.22, "sinus", bruit=True)
        self.son_portail = creer_son([440, 660, 880, 660], 260, 0.2, "sinus")
        self.son_degat = creer_son([190, 130, 95], 260, 0.25, "carre")
        self.son_ouverture = creer_son([523, 659, 784, 1046], 350, 0.22, "triangle")
        self.son_victoire = creer_son([523, 659, 784, 1046, 1318], 550, 0.25, "sinus")

    def jouer(self, son):
        if son is not None:
            try:
                son.play()
            except Exception:
                pass

    def jouer_gemme(self, combo):
        idx = min(len(self.sons_gemme) - 1, max(0, combo - 1))
        self.jouer(self.sons_gemme[idx])