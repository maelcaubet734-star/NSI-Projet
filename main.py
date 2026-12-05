import sys
import pygame
from parametres import LARGEUR, HAUTEUR, IMAGES_PAR_SECONDE, creer_polices
from audio import GestionnaireAudio
from modele import ModeleLabyrinthe
from rendu import RenduLabyrinthe


def main():
    pygame.init()
    pygame.display.set_caption("Grand Labyrinthe Magique 2D")

    ecran = pygame.display.set_mode((LARGEUR, HAUTEUR))
    horloge = pygame.time.Clock()
    polices = creer_polices()

    audio = GestionnaireAudio()
    modele = ModeleLabyrinthe(audio)
    rendu = RenduLabyrinthe(ecran, polices)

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
                    audio.basculer_ambiance_r()
                    modele.reinitialiser()
                elif evenement.key == pygame.K_SPACE:
                    modele.declencher_dash()

        touches = pygame.key.get_pressed()
        modele.mettre_a_jour(delta_temps, touches)
        rendu.tout_dessiner(modele)
        pygame.display.flip()

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
