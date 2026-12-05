import pygame

LARGEUR, HAUTEUR = 1280, 720
TAILLE_CASE = 64
COLONNES, LIGNES = 41, 41
IMAGES_PAR_SECONDE = 60

NB_GEMMES = 20
GEMMES_REQUISES = 10
NB_TURBOS = 6
NB_SENTINELLES = 7
NB_PIEGES = 10

DUREE_TURBO = 3.2
COOLDOWN_PORTAIL = 1.2
COOLDOWN_DASH = 1.4
DUREE_DASH = 0.16

FOND_SOL = (34, 32, 46)
SOL_ALT = (40, 38, 54)
JOINT_SOL = (26, 24, 36)

MUR_DESSUS = (88, 84, 118)
MUR_FACE = (56, 53, 78)
MUR_BORD = (125, 120, 165)
OMBRE_MUR = (18, 16, 26)

JAUNE = (240, 210, 110)
OR = (255, 215, 50)
OR_CLAIR = (255, 250, 180)
BLANC = (245, 245, 255)
VERT = (65, 245, 145)
ROUGE = (255, 70, 95)
TURBO_COUL = (255, 140, 35)
PORTAIL_A = (190, 75, 255)
PORTAIL_B = (45, 225, 255)
COULEUR_BOULE = (55, 165, 255)
REFLET_BOULE = (195, 235, 255)
NOIR = (10, 9, 15)


def creer_polices():
    return {
        "normale": pygame.font.SysFont("consolas", 20, bold=True),
        "petite": pygame.font.SysFont("consolas", 15, bold=True),
        "flottante": pygame.font.SysFont("consolas", 18, bold=True),
        "grande": pygame.font.SysFont("consolas", 48, bold=True),
    }