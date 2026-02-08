import pygame
import os

class SoundPlayer:
    def __init__(self, notas):
        pygame.mixer.init()
        self.notas = notas
        self.sonidos = {}

        for nota in self.notas:
            ruta_sonido = os.path.join("resources", "sounds", f"{nota}.mp3")
            if os.path.exists(ruta_sonido):
                self.sonidos[nota] = pygame.mixer.Sound(ruta_sonido)
            else:
                print(f"Advertencia: {ruta_sonido} no encontrado.")

    def play_note_by_index(self, indice):
        if 0 <= indice < len(self.notas):
            nota = self.notas[indice]
            if nota in self.sonidos:
                self.sonidos[nota].play()
