"""
main.py - Ponto de entrada do Show do Gugão.
Gerencia a janela principal, transição de telas e áudio.
"""

import sys
import os
from PySide6.QtWidgets import QApplication, QMainWindow, QStackedWidget
from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon
from paths import resource_path, writable_path
from game_logic import GameLogic
from screens import StartScreen, GameScreen, GameOverScreen, VictoryScreen, RankingScreen

# Áudio opcional via pygame
try:
    import pygame
    HAS_PYGAME = True
except ImportError:
    HAS_PYGAME = False


class MainWindow(QMainWindow):
    """Janela principal que gerencia todas as telas do jogo."""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Show do Gugão")
        self.resize(1280, 800)
        self.setMinimumSize(1024, 700)

        # Cor de fundo global (as telas pintam por cima com seus próprios gradientes)
        self.setStyleSheet("background-color: #020310;")

        # Ícone da janela (se existir)
        icon_path = resource_path(os.path.join("assets", "images", "icon.png"))
        if os.path.exists(icon_path):
            self.setIcon(QIcon(icon_path))

        # Áudio
        self._volume = 0.7  # Volume global (0.0 a 1.0)
        if HAS_PYGAME:
            pygame.mixer.init()
            self.load_sounds()

        # Lógica do jogo
        self.logic = GameLogic()

        # Container de telas
        self.stacked_widget = QStackedWidget()
        self.setCentralWidget(self.stacked_widget)

        self.init_screens()
        self.stacked_widget.setCurrentWidget(self.start_screen)

        # Toca o áudio de abertura ao abrir o jogo
        self.play_sound("opening")

    # ── Áudio ──
    def load_sounds(self):
        self.sounds = {}
        sound_files = {
            "correct": "correct.mp3",
            "wrong": "wrong.mp3",
            "skip": "skip.mp3",
            "eliminate": "eliminate.mp3",
            "opening": "abertura.mp3",
        }
        for key, filename in sound_files.items():
            path = resource_path(os.path.join("assets", "sounds", filename))
            if os.path.exists(path):
                self.sounds[key] = pygame.mixer.Sound(path)
            else:
                self.sounds[key] = None

        # Caminho da música de fundo (usa pygame.mixer.music para loop)
        self.bgm_path = resource_path(os.path.join("assets", "sounds", "suspense.mp3"))
        if not os.path.exists(self.bgm_path):
            self.bgm_path = None

        # Carregar vozes do apresentador
        self.voice_sounds = {}
        voice_dir = resource_path(os.path.join("assets", "sounds", "voice"))
        if os.path.isdir(voice_dir):
            for fname in os.listdir(voice_dir):
                name, ext = os.path.splitext(fname)
                if ext.lower() in (".mp3", ".wav", ".ogg"):
                    try:
                        self.voice_sounds[name] = pygame.mixer.Sound(
                            os.path.join(voice_dir, fname)
                        )
                    except Exception:
                        pass  # Ignora arquivos com problema

    def play_sound(self, sound_name):
        if HAS_PYGAME and hasattr(self, 'sounds'):
            sound = self.sounds.get(sound_name)
            if sound:
                sound.play()

    def stop_sound_effects(self):
        """Para apenas os efeitos sonoros (canais), sem parar a música de fundo."""
        if HAS_PYGAME:
            pygame.mixer.stop()  # Para Sound channels, não mixer.music

    def play_bgm(self):
        """Inicia a música de fundo em loop infinito."""
        if HAS_PYGAME and self.bgm_path:
            try:
                pygame.mixer.music.load(self.bgm_path)
                pygame.mixer.music.set_volume(self._volume)
                pygame.mixer.music.play(loops=-1)  # Loop infinito
            except Exception:
                pass

    def stop_bgm(self):
        """Para a música de fundo."""
        if HAS_PYGAME:
            pygame.mixer.music.stop()

    def stop_all_audio(self):
        """Para tudo: efeitos + música de fundo."""
        self.stop_sound_effects()
        self.stop_bgm()

    def set_volume(self, volume):
        """Ajusta o volume global (0.0 a 1.0) em todos os canais do pygame."""
        self._volume = max(0.0, min(1.0, volume))
        if HAS_PYGAME:
            # Aplica volume nos efeitos sonoros
            if hasattr(self, 'sounds'):
                for sound in self.sounds.values():
                    if sound:
                        sound.set_volume(self._volume)
            if hasattr(self, 'voice_sounds'):
                for sound in self.voice_sounds.values():
                    if sound:
                        sound.set_volume(self._volume)
            # Aplica volume na música de fundo
            pygame.mixer.music.set_volume(self._volume)
        # Sincroniza o controle de volume entre telas
        self._sync_volume_sliders()

    def _sync_volume_sliders(self):
        """Mantém os sliders de volume sincronizados entre as telas."""
        vol_int = int(self._volume * 100)
        if hasattr(self, 'start_screen') and hasattr(self.start_screen, 'volume_control'):
            slider = self.start_screen.volume_control.slider
            if slider.value() != vol_int:
                slider.blockSignals(True)
                slider.setValue(vol_int)
                slider.blockSignals(False)
                self.start_screen.volume_control._volume = self._volume
                self.start_screen.volume_control._update_ui()
        if hasattr(self, 'game_screen') and hasattr(self.game_screen, 'volume_control'):
            slider = self.game_screen.volume_control.slider
            if slider.value() != vol_int:
                slider.blockSignals(True)
                slider.setValue(vol_int)
                slider.blockSignals(False)
                self.game_screen.volume_control._volume = self._volume
                self.game_screen.volume_control._update_ui()

    def play_voice(self, voice_key):
        """Toca o áudio de voz do apresentador correspondente à chave."""
        if HAS_PYGAME and hasattr(self, 'voice_sounds'):
            sound = self.voice_sounds.get(voice_key)
            if sound:
                sound.play()

    # ── Telas ──
    def init_screens(self):
        self.start_screen = StartScreen(
            self.start_game,
            volume_callback=self.set_volume,
            ranking_callback=self.show_ranking_screen
        )
        self.game_screen = GameScreen(
            self.logic,
            self.handle_answer,
            self.handle_skip,
            self.handle_half,
            self.handle_stop,
            play_voice_callback=self.play_voice,
            volume_callback=self.set_volume,
        )
        self.game_over_screen = GameOverScreen(self.show_start_screen)
        self.victory_screen = VictoryScreen(self.show_start_screen)
        self.ranking_screen = RankingScreen(self.show_start_screen)

        self.stacked_widget.addWidget(self.start_screen)
        self.stacked_widget.addWidget(self.game_screen)
        self.stacked_widget.addWidget(self.game_over_screen)
        self.stacked_widget.addWidget(self.victory_screen)
        self.stacked_widget.addWidget(self.ranking_screen)

    def show_start_screen(self):
        self.stop_all_audio()
        self.stacked_widget.setCurrentWidget(self.start_screen)

    def start_game(self, player_name=""):
        self.stop_all_audio()  # Para o áudio de abertura
        self.logic.player_name = player_name
        self.logic.reset_game()
        self.next_question()
        self.stacked_widget.setCurrentWidget(self.game_screen)
        self.play_bgm()  # Música de fundo em loop

    def next_question(self):
        q = self.logic.get_next_question()
        if q:
            self.game_screen.load_question(q)
        else:
            self.show_victory()

    # ── Callbacks do jogo ──
    def handle_answer(self, index):
        self.stop_sound_effects()  # Para efeitos, BGM continua
        q = self.game_screen.current_question
        is_correct = self.logic.check_answer(q, index)

        if is_correct:
            self.play_sound("correct")

            def on_continue():
                if self.logic.current_level > self.logic.max_levels:
                    self.show_victory()
                else:
                    self.next_question()

            self.game_screen.show_result(True, q['correct_index'], on_continue)
        else:
            self.play_sound("wrong")

            # Atualizar vidas na tela
            self.game_screen.lives_widget.set_lives(self.logic.lives)

            if self.logic.is_game_over():
                # Perdeu todas as vidas - game over
                def on_continue():
                    self.show_game_over(self.logic.get_safe_prize())

                self.game_screen.show_result(False, q['correct_index'], on_continue)
            else:
                # Ainda tem vidas - continua jogando
                def on_continue():
                    self.next_question()

                self.game_screen.show_result(False, q['correct_index'], on_continue)

    def handle_skip(self):
        if self.logic.use_skip():
            self.play_sound("skip")
            self.next_question()

    def handle_half(self):
        q = self.game_screen.current_question
        result = self.logic.use_half_half(q)
        if result:
            self.play_sound("eliminate")
        return result

    def handle_stop(self):
        self.stop_all_audio()
        prize = self.logic.get_safe_prize()
        if self.logic.current_level > 1:
            prize = self.logic.get_prize(self.logic.current_level - 1)
        self.show_game_over(prize)

    def show_game_over(self, prize):
        self.stop_bgm()
        self.logic.save_to_ranking()
        self.game_over_screen.set_info(
            prize,
            score=self.logic.questions_correct,
            player_name=self.logic.player_name
        )
        self.stacked_widget.setCurrentWidget(self.game_over_screen)

    def show_victory(self):
        self.stop_all_audio()
        self.logic.save_to_ranking()
        self.victory_screen.set_prize(
            self.logic.get_prize(self.logic.max_levels),
            score=self.logic.questions_correct,
            player_name=self.logic.player_name
        )
        self.stacked_widget.setCurrentWidget(self.victory_screen)

    def show_ranking_screen(self):
        ranking = self.logic.load_ranking()
        self.ranking_screen.set_ranking(ranking)
        self.stacked_widget.setCurrentWidget(self.ranking_screen)


if __name__ == "__main__":
    app = QApplication(sys.argv)

    # Estilo global do app
    app.setStyle("Fusion")

    window = MainWindow()
    window.show()
    # Descomente para tela cheia:
    # window.showFullScreen()
    sys.exit(app.exec())
