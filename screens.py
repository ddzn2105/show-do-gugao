"""
screens.py - Telas do jogo Show do Gugão.
Layout baseado na imagem de referência:
  - Esquerda: Escada de prêmios (níveis 1-20)
  - Centro: Apresentador (Gugão) + Pergunta + Alternativas
  - Direita: Painéis de ajuda (Pulos, Eliminar 2, Prêmio)
"""

import os
import random
from paths import resource_path
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QGridLayout,
    QSpacerItem, QSizePolicy, QFrame, QGraphicsDropShadowEffect,
    QScrollArea
)
from PySide6.QtCore import Qt, QTimer, QRect
from PySide6.QtGui import (
    QPixmap, QFont, QPainter, QColor, QLinearGradient, QBrush,
    QPen, QRadialGradient, QCursor
)
from ui_components import (
    NeonButton, OptionButton, QuestionBox, SpeechBubble,
    PrizeLadderWidget, HelpPanelWidget, VolumeControlWidget,
    NameInputWidget, LivesWidget, RankingTableWidget
)


# =============================================================================
# Fundo com efeito de palco / auditório
# =============================================================================
class StageBackground(QWidget):
    """Widget de fundo que pinta um gradiente radial azul-escuro com raios de luz."""

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        w = self.width()
        h = self.height()

        # Gradiente radial central (luz de palco)
        radial = QRadialGradient(w / 2, h * 0.3, max(w, h) * 0.8)
        radial.setColorAt(0, QColor(15, 25, 80, 255))
        radial.setColorAt(0.3, QColor(8, 12, 50, 255))
        radial.setColorAt(0.7, QColor(4, 6, 25, 255))
        radial.setColorAt(1, QColor(2, 3, 15, 255))
        painter.setBrush(QBrush(radial))
        painter.setPen(Qt.NoPen)
        painter.drawRect(0, 0, w, h)

        # Linhas horizontais de luz neon (estilo estúdio)
        painter.setPen(QPen(QColor(0, 100, 255, 25), 1))
        for y_pos in range(0, h, 40):
            painter.drawLine(0, y_pos, w, y_pos)

        # Brilhos laterais
        for side_x in [0, w]:
            glow = QRadialGradient(side_x, h * 0.4, 300)
            glow.setColorAt(0, QColor(0, 80, 255, 30))
            glow.setColorAt(1, QColor(0, 0, 0, 0))
            painter.setBrush(QBrush(glow))
            painter.setPen(Qt.NoPen)
            painter.drawEllipse(side_x - 300, int(h * 0.4) - 300, 600, 600)

        painter.end()


# =============================================================================
# TELA INICIAL
# =============================================================================
class StartScreen(StageBackground):
    """Tela de início com logo, input de nome e botão JOGAR."""

    def __init__(self, start_callback, volume_callback=None, ranking_callback=None):
        super().__init__()
        self.start_callback = start_callback
        layout = QVBoxLayout()
        layout.setContentsMargins(50, 30, 50, 30)
        self.setLayout(layout)

        layout.addSpacerItem(QSpacerItem(20, 40, QSizePolicy.Minimum, QSizePolicy.Expanding))

        # Logo "SHOW DO GUGÃO"
        logo_container = QVBoxLayout()
        logo_container.setSpacing(0)

        lbl_show = QLabel("SHOW")
        lbl_show.setFont(QFont("Arial", 28, QFont.Bold))
        lbl_show.setAlignment(Qt.AlignCenter)
        lbl_show.setStyleSheet("color: #ffcc00; background: transparent; letter-spacing: 8px;")
        logo_container.addWidget(lbl_show)

        lbl_do = QLabel("DO")
        lbl_do.setFont(QFont("Arial", 18, QFont.Bold))
        lbl_do.setAlignment(Qt.AlignCenter)
        lbl_do.setStyleSheet("color: #ffffff; background: transparent; letter-spacing: 5px;")
        logo_container.addWidget(lbl_do)

        lbl_gugao = QLabel("GUGÃO")
        lbl_gugao.setFont(QFont("Arial", 64, QFont.Bold))
        lbl_gugao.setAlignment(Qt.AlignCenter)
        lbl_gugao.setStyleSheet("color: #fca311; background: transparent; letter-spacing: 4px;")
        # Sombra no título
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(30)
        shadow.setColor(QColor("#fca311"))
        shadow.setOffset(0, 0)
        lbl_gugao.setGraphicsEffect(shadow)
        logo_container.addWidget(lbl_gugao)

        layout.addLayout(logo_container)
        layout.addSpacing(20)

        # Imagem do Apresentador
        self.image_label = QLabel()
        self.image_label.setAlignment(Qt.AlignCenter)
        self.image_label.setStyleSheet("background: transparent;")
        self._load_presenter_image()
        layout.addWidget(self.image_label)

        layout.addSpacing(15)

        # Subtítulo
        sub = QLabel("Você tem coragem de ir até o final?")
        sub.setFont(QFont("Arial", 16))
        sub.setAlignment(Qt.AlignCenter)
        sub.setStyleSheet("color: #aabbdd; background: transparent;")
        layout.addWidget(sub)

        layout.addSpacing(15)

        # Input de nome
        name_row = QHBoxLayout()
        name_row.setAlignment(Qt.AlignCenter)
        self.name_input = NameInputWidget()
        self.name_input.nameSubmitted.connect(self._on_name_submitted)
        name_row.addWidget(self.name_input)
        layout.addLayout(name_row)

        # Aviso de nome
        self.lbl_name_warning = QLabel("")
        self.lbl_name_warning.setFont(QFont("Arial", 11))
        self.lbl_name_warning.setAlignment(Qt.AlignCenter)
        self.lbl_name_warning.setStyleSheet("color: #ff6666; background: transparent;")
        layout.addWidget(self.lbl_name_warning)

        layout.addSpacing(10)

        # Botões JOGAR e RANKING
        btn_layout = QHBoxLayout()
        btn_layout.setAlignment(Qt.AlignCenter)
        btn_layout.setSpacing(20)

        start_btn = NeonButton("▶  JOGAR")
        start_btn.setMinimumWidth(250)
        start_btn.setMinimumHeight(60)
        start_btn.clicked.connect(self._try_start)
        btn_layout.addWidget(start_btn)

        ranking_btn = NeonButton("🏆  RANKING")
        ranking_btn.setMinimumWidth(200)
        ranking_btn.setMinimumHeight(60)
        ranking_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #1a1a20, stop:0.5 #0d0d18, stop:1 #1a1a20);
                color: #00cc88;
                border: 2px solid #006644;
                border-radius: 28px;
                padding: 12px 30px;
                font-size: 15px;
                font-weight: bold;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #1a2a30, stop:0.5 #0d1a20, stop:1 #1a2a30);
                border: 2px solid #00cc88;
                color: #ffffff;
            }
        """)
        if ranking_callback:
            ranking_btn.clicked.connect(ranking_callback)
        btn_layout.addWidget(ranking_btn)

        layout.addLayout(btn_layout)

        layout.addSpacerItem(QSpacerItem(20, 40, QSizePolicy.Minimum, QSizePolicy.Expanding))

        # Controle de volume (canto inferior direito)
        vol_row = QHBoxLayout()
        vol_row.addSpacerItem(QSpacerItem(20, 10, QSizePolicy.Expanding, QSizePolicy.Minimum))
        self.volume_control = VolumeControlWidget(initial_volume=0.7)
        if volume_callback:
            self.volume_control.volumeChanged.connect(volume_callback)
        vol_row.addWidget(self.volume_control)
        layout.addLayout(vol_row)

    def _try_start(self):
        name = self.name_input.get_name()
        if not name:
            self.lbl_name_warning.setText("⚠️ Digite seu nome para jogar!")
            self.name_input.focus()
            return
        self.lbl_name_warning.setText("")
        self.start_callback(name)

    def _on_name_submitted(self, name):
        self._try_start()

    def get_player_name(self):
        return self.name_input.get_name()

    def _load_presenter_image(self):
        for ext in ["png", "jpg", "jpeg"]:
            path = resource_path(os.path.join("assets", "images", f"presenter.{ext}"))
            if os.path.exists(path):
                pixmap = QPixmap(path)
                if not pixmap.isNull():
                    self.image_label.setPixmap(
                        pixmap.scaled(320, 320, Qt.KeepAspectRatio, Qt.SmoothTransformation)
                    )
                    return
        # Placeholder
        self.image_label.setText("[ Salve presenter.png em assets/images/ ]")
        self.image_label.setStyleSheet(
            "color: #556; background: transparent; border: 2px dashed #334; padding: 30px; font-size: 14px;"
        )
        self.image_label.setMinimumHeight(200)


# =============================================================================
# TELA DE JOGO PRINCIPAL
# =============================================================================
class GameScreen(StageBackground):
    """
    Tela principal do jogo com layout fiel à imagem de referência:
      [Escada de Prêmios] | [Apresentador + Pergunta + Opções] | [Painéis de Ajuda]
    """

    # Frases do apresentador: (chave_do_arquivo, texto_exibido)
    # A chave corresponde ao nome do arquivo .mp3/.wav em assets/sounds/voice/
    PHRASES_NEW_QUESTION = [
        ("essa_ta_facil",       "Essa está fácil!"),
        ("valendo_dinheiro",    "Valendo muito dinheiro!"),
        ("preste_atencao",      "Preste atenção!"),
        ("qual_sera_correta",   "Qual será a correta?"),
        ("olha_essa",           "Olha essa aí..."),
        ("vamos_la",            "Vamos lá, jogador!"),
        ("concentre_se",        "Concentre-se!"),
        ("essa_e_boa",          "Essa é boa!"),
        ("eu_sei_resposta",     "Eu sei a resposta... e você?"),
    ]
    PHRASES_CONFIRM = [
        ("tem_certeza",         "Tem certeza absoluta?"),
        ("resposta_final",      "Essa é sua resposta final?"),
        ("nao_quer_mudar",      "Não quer mudar?"),
        ("certeza_pense_bem",   "Certeza? Pense bem..."),
    ]

    def __init__(self, logic, answer_callback, skip_callback, half_callback, stop_callback,
                 play_voice_callback=None, volume_callback=None):
        super().__init__()
        self.volume_callback = volume_callback
        self.logic = logic
        self.answer_callback = answer_callback
        self.skip_callback = skip_callback
        self.half_callback = half_callback
        self.stop_callback = stop_callback
        self.play_voice = play_voice_callback  # callback: play_voice(voice_key)

        self.selected_index = None
        self.waiting_confirmation = False
        self.current_question = None

        self.setup_ui()

    def setup_ui(self):
        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(10)
        self.setLayout(main_layout)

        # ── COLUNA ESQUERDA: Escada de Prêmios ──
        self.prize_ladder = PrizeLadderWidget(self.logic.prizes)
        main_layout.addWidget(self.prize_ladder)

        # ── COLUNA CENTRAL: Apresentador + Pergunta + Opções ──
        center_col = QVBoxLayout()
        center_col.setSpacing(8)
        main_layout.addLayout(center_col, stretch=1)

        # Linha do título "SHOW DO GUGÃO"
        top_row = QHBoxLayout()
        top_row.setSpacing(10)

        # Título pequeno no canto superior
        title_lbl = QLabel("SHOW DO GUGÃO")
        title_lbl.setFont(QFont("Arial", 20, QFont.Bold))
        title_lbl.setStyleSheet("color: #fca311; background: transparent;")
        shadow_title = QGraphicsDropShadowEffect()
        shadow_title.setBlurRadius(20)
        shadow_title.setColor(QColor("#fca311"))
        shadow_title.setOffset(0, 0)
        title_lbl.setGraphicsEffect(shadow_title)
        top_row.addWidget(title_lbl)

        top_row.addSpacerItem(QSpacerItem(20, 10, QSizePolicy.Expanding, QSizePolicy.Minimum))

        # Controle de volume na tela de jogo
        self.volume_control = VolumeControlWidget(initial_volume=0.7)
        if self.volume_callback:
            self.volume_control.volumeChanged.connect(self.volume_callback)
        top_row.addWidget(self.volume_control)

        center_col.addLayout(top_row)

        # Balão de fala (centralizado acima do apresentador)
        bubble_row = QHBoxLayout()
        bubble_row.setAlignment(Qt.AlignCenter)
        self.bubble = SpeechBubble("E aí, preparado?\nVamos jogar Show do Gugão!")
        self.bubble.setFixedWidth(300)
        bubble_row.addWidget(self.bubble)
        center_col.addLayout(bubble_row)

        # Imagem do apresentador (centralizada)
        self.presenter_label = QLabel()
        self.presenter_label.setAlignment(Qt.AlignCenter)
        self.presenter_label.setStyleSheet("background: transparent;")
        self._load_presenter()
        center_col.addWidget(self.presenter_label, stretch=1)

        # Caixa de Pergunta
        self.question_box = QuestionBox()
        center_col.addWidget(self.question_box)

        # Opções (2x2 grid)
        options_grid = QGridLayout()
        options_grid.setSpacing(8)
        self.btn_options = []
        letters = ['A', 'B', 'C', 'D']
        for i in range(4):
            btn = OptionButton(letters[i], f"Opção {i+1}")
            btn.clicked.connect(lambda checked=False, idx=i: self.on_option_clicked(idx))
            self.btn_options.append(btn)
            options_grid.addWidget(btn, i // 2, i % 2)
        center_col.addLayout(options_grid)

        # Botão "Parar" discreto
        stop_row = QHBoxLayout()
        stop_row.setAlignment(Qt.AlignCenter)
        self.btn_stop = NeonButton("✋ PARAR E LEVAR O PRÊMIO")
        self.btn_stop.setMaximumWidth(350)
        self.btn_stop.setMinimumHeight(40)
        self.btn_stop.setFont(QFont("Arial", 11, QFont.Bold))
        self.btn_stop.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #2a1a1a, stop:1 #1a0a0a);
                color: #ff6666;
                border: 2px solid #553333;
                border-radius: 20px;
                padding: 8px 30px;
            }
            QPushButton:hover {
                background: #3a1a1a;
                border: 2px solid #ff6666;
                color: #ffffff;
            }
        """)
        self.btn_stop.clicked.connect(self.stop_callback)
        stop_row.addWidget(self.btn_stop)
        center_col.addLayout(stop_row)

        # ── COLUNA DIREITA: Painéis de Ajuda ──
        right_col = QVBoxLayout()
        right_col.setSpacing(12)
        main_layout.addLayout(right_col)

        right_col.addSpacerItem(QSpacerItem(20, 20, QSizePolicy.Minimum, QSizePolicy.Expanding))

        # Painel Vidas (corações)
        self.lives_widget = LivesWidget(max_lives=3)
        right_col.addWidget(self.lives_widget)

        # Painel Pulos
        self.panel_skip = HelpPanelWidget("PULOS", "»", "3/3", "#0088ff")
        self.panel_skip.setCursor(QCursor(Qt.PointingHandCursor))
        self.panel_skip.mousePressEvent = lambda e: self.on_skip_clicked()
        right_col.addWidget(self.panel_skip)

        # Painel Eliminar 2
        self.panel_half = HelpPanelWidget("ELIMINAR\n2 OPÇÕES", "✂", "1/1", "#ff6600")
        self.panel_half.setCursor(QCursor(Qt.PointingHandCursor))
        self.panel_half.mousePressEvent = lambda e: self.on_half_clicked()
        right_col.addWidget(self.panel_half)

        # Painel Prêmio Atual
        self.panel_prize = HelpPanelWidget("PRÊMIO", "$", "R$ 0", "#00cc44")
        right_col.addWidget(self.panel_prize)

        right_col.addSpacerItem(QSpacerItem(20, 20, QSizePolicy.Minimum, QSizePolicy.Expanding))

    def _load_presenter(self):
        for ext in ["png", "jpg", "jpeg"]:
            path = resource_path(os.path.join("assets", "images", f"presenter.{ext}"))
            if os.path.exists(path):
                pixmap = QPixmap(path)
                if not pixmap.isNull():
                    self.presenter_label.setPixmap(
                        pixmap.scaled(350, 350, Qt.KeepAspectRatio, Qt.SmoothTransformation)
                    )
                    return
        self.presenter_label.setText("[GUGÃO]")
        self.presenter_label.setStyleSheet("color: #445; background: transparent; font-size: 20px;")
        self.presenter_label.setMinimumHeight(200)

    # ── Interação com opções ──
    def on_option_clicked(self, index):
        if not self.btn_options[index].isEnabled():
            return

        if not self.waiting_confirmation:
            self.selected_index = index
            self.waiting_confirmation = True
            for i, btn in enumerate(self.btn_options):
                if btn.isEnabled():
                    btn.set_style_state(
                        OptionButton.STYLE_SELECTED if i == index else OptionButton.STYLE_NORMAL
                    )
            key, text = random.choice(self.PHRASES_CONFIRM)
            self.bubble.set_text(text)
            if self.play_voice:
                self.play_voice(key)
        else:
            if self.selected_index == index:
                # Confirmado!
                self.lock_interface()
                self.bubble.set_text("Certa resposta? Vamos ver...")
                if self.play_voice:
                    self.play_voice("vamos_ver")
                QTimer.singleShot(4000, lambda: self.answer_callback(self.selected_index))
            else:
                # Mudou de ideia
                self.selected_index = index
                for i, btn in enumerate(self.btn_options):
                    if btn.isEnabled():
                        btn.set_style_state(
                            OptionButton.STYLE_SELECTED if i == index else OptionButton.STYLE_NORMAL
                        )

    def lock_interface(self):
        for btn in self.btn_options:
            btn.setEnabled(False)

    def load_question(self, question):
        self.current_question = question
        self.waiting_confirmation = False
        self.selected_index = None

        self.question_box.set_question(question['question'])

        for i in range(4):
            self.btn_options[i].set_option_text(question['options'][i])
            self.btn_options[i].setEnabled(True)
            self.btn_options[i].set_style_state(OptionButton.STYLE_NORMAL)

        # Atualizar painéis laterais
        self.panel_skip.set_value(f"{self.logic.skips_remaining}/3")
        self.panel_half.set_value("0/1" if self.logic.half_half_used else "1/1")
        self.lives_widget.set_lives(self.logic.lives)

        prize_str = f"R$ {self.logic.get_current_prize():,}".replace(",", ".")
        self.panel_prize.set_value(prize_str)

        self.prize_ladder.set_level(self.logic.current_level)
        self.btn_stop.setEnabled(True)

        key, text = random.choice(self.PHRASES_NEW_QUESTION)
        self.bubble.set_text(text)
        if self.play_voice:
            self.play_voice(key)

    def on_skip_clicked(self):
        if self.logic.skips_remaining > 0:
            self.skip_callback()

    def on_half_clicked(self):
        if not self.logic.half_half_used:
            indices = self.half_callback()
            if indices:
                for i in indices:
                    self.btn_options[i].set_option_text("")
                    self.btn_options[i].setEnabled(False)
                    self.btn_options[i].set_style_state(OptionButton.STYLE_DISABLED)
                self.panel_half.set_value("0/1")
                self.bubble.set_text("Aí está! Duas a menos pra você!")
                if self.play_voice:
                    self.play_voice("duas_a_menos")

    def show_result(self, is_correct, correct_index, on_continue):
        if is_correct:
            self.btn_options[self.selected_index].set_style_state(OptionButton.STYLE_CORRECT)
            self.bubble.set_text("Resposta certa! Parabéns! 🎉")
            if self.play_voice:
                self.play_voice("resposta_certa")
            QTimer.singleShot(4000, on_continue)
        else:
            if self.selected_index is not None:
                self.btn_options[self.selected_index].set_style_state(OptionButton.STYLE_INCORRECT)
            self.btn_options[correct_index].set_style_state(OptionButton.STYLE_CORRECT)
            self.bubble.set_text("Que pena, você errou... 😢")
            if self.play_voice:
                self.play_voice("voce_errou")
            QTimer.singleShot(3500, on_continue)


# =============================================================================
# TELA DE GAME OVER
# =============================================================================
class GameOverScreen(StageBackground):
    """Tela de derrota."""

    def __init__(self, restart_callback):
        super().__init__()
        layout = QVBoxLayout()
        layout.setContentsMargins(50, 20, 50, 20)
        self.setLayout(layout)

        layout.addSpacerItem(QSpacerItem(20, 20, QSizePolicy.Minimum, QSizePolicy.Expanding))

        # Ícone triste
        icon = QLabel("😢")
        icon.setFont(QFont("Arial", 50))
        icon.setAlignment(Qt.AlignCenter)
        icon.setStyleSheet("background: transparent;")
        layout.addWidget(icon)

        title = QLabel("QUE PENA!")
        title.setFont(QFont("Arial", 42, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("color: #ff4444; background: transparent;")
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(30)
        shadow.setColor(QColor("#ff0000"))
        shadow.setOffset(0, 0)
        title.setGraphicsEffect(shadow)
        layout.addWidget(title)

        self.lbl_msg = QLabel("Mais sorte da próxima vez!")
        self.lbl_msg.setFont(QFont("Arial", 16))
        self.lbl_msg.setAlignment(Qt.AlignCenter)
        self.lbl_msg.setStyleSheet("color: #aabbcc; background: transparent;")
        layout.addWidget(self.lbl_msg)

        # Info de acertos
        self.lbl_score = QLabel("")
        self.lbl_score.setFont(QFont("Arial", 18, QFont.Bold))
        self.lbl_score.setAlignment(Qt.AlignCenter)
        self.lbl_score.setStyleSheet("color: #00cc88; background: transparent;")
        layout.addWidget(self.lbl_score)

        layout.addSpacing(10)

        self.lbl_prize = QLabel("Prêmio: R$ 0")
        self.lbl_prize.setFont(QFont("Arial", 28, QFont.Bold))
        self.lbl_prize.setAlignment(Qt.AlignCenter)
        self.lbl_prize.setStyleSheet("color: #fca311; background: transparent;")
        layout.addWidget(self.lbl_prize)

        layout.addSpacing(15)

        btn_row = QHBoxLayout()
        btn_row.setAlignment(Qt.AlignCenter)
        btn = NeonButton("🔄  JOGAR NOVAMENTE")
        btn.setMinimumWidth(280)
        btn.clicked.connect(restart_callback)
        btn_row.addWidget(btn)
        layout.addLayout(btn_row)

        layout.addSpacerItem(QSpacerItem(20, 20, QSizePolicy.Minimum, QSizePolicy.Expanding))

    def set_info(self, won_prize, score=0, player_name=""):
        self.lbl_prize.setText(f"Prêmio Final: R$ {won_prize:,}".replace(",", "."))
        self.lbl_score.setText(f"✅ {player_name} acertou {score} pergunta{'s' if score != 1 else ''}!")
        if won_prize > 0:
            self.lbl_msg.setText("Mas pelo menos você levou algo!")
        else:
            self.lbl_msg.setText("Mais sorte da próxima vez!")


# =============================================================================
# TELA DE VITÓRIA
# =============================================================================
class VictoryScreen(StageBackground):
    """Tela de vitória (completou os 20 níveis)."""

    def __init__(self, restart_callback):
        super().__init__()
        layout = QVBoxLayout()
        layout.setContentsMargins(50, 20, 50, 20)
        self.setLayout(layout)

        layout.addSpacerItem(QSpacerItem(20, 20, QSizePolicy.Minimum, QSizePolicy.Expanding))

        # Ícone
        icon = QLabel("🏆")
        icon.setFont(QFont("Arial", 60))
        icon.setAlignment(Qt.AlignCenter)
        icon.setStyleSheet("background: transparent;")
        layout.addWidget(icon)

        title = QLabel("PARABÉNS!")
        title.setFont(QFont("Arial", 48, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("color: #00ff88; background: transparent;")
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(30)
        shadow.setColor(QColor("#00ff88"))
        shadow.setOffset(0, 0)
        title.setGraphicsEffect(shadow)
        layout.addWidget(title)

        subtitle = QLabel("Você venceu o SHOW DO GUGÃO!")
        subtitle.setFont(QFont("Arial", 20))
        subtitle.setAlignment(Qt.AlignCenter)
        subtitle.setStyleSheet("color: #ffffff; background: transparent;")
        layout.addWidget(subtitle)

        # Acertos
        self.lbl_score = QLabel("")
        self.lbl_score.setFont(QFont("Arial", 18, QFont.Bold))
        self.lbl_score.setAlignment(Qt.AlignCenter)
        self.lbl_score.setStyleSheet("color: #00cc88; background: transparent;")
        layout.addWidget(self.lbl_score)

        layout.addSpacing(10)

        self.lbl_prize = QLabel("R$ 1.000.000")
        self.lbl_prize.setFont(QFont("Arial", 40, QFont.Bold))
        self.lbl_prize.setAlignment(Qt.AlignCenter)
        self.lbl_prize.setStyleSheet("color: #fca311; background: transparent;")
        shadow2 = QGraphicsDropShadowEffect()
        shadow2.setBlurRadius(25)
        shadow2.setColor(QColor("#fca311"))
        shadow2.setOffset(0, 0)
        self.lbl_prize.setGraphicsEffect(shadow2)
        layout.addWidget(self.lbl_prize)

        layout.addSpacing(15)

        btn_row = QHBoxLayout()
        btn_row.setAlignment(Qt.AlignCenter)
        btn = NeonButton("🔄  JOGAR NOVAMENTE")
        btn.setMinimumWidth(280)
        btn.clicked.connect(restart_callback)
        btn_row.addWidget(btn)
        layout.addLayout(btn_row)

        layout.addSpacerItem(QSpacerItem(20, 20, QSizePolicy.Minimum, QSizePolicy.Expanding))

    def set_prize(self, prize, score=0, player_name=""):
        self.lbl_prize.setText(f"R$ {prize:,}".replace(",", "."))
        self.lbl_score.setText(f"✅ {player_name} acertou TODAS as {score} perguntas!")


# =============================================================================
# TELA DE RANKING
# =============================================================================
class RankingScreen(StageBackground):
    """Tela de ranking com tabela de pontuações."""

    def __init__(self, back_callback):
        super().__init__()
        layout = QVBoxLayout()
        layout.setContentsMargins(50, 20, 50, 20)
        self.setLayout(layout)

        layout.addSpacing(15)

        # Título
        title = QLabel("🏆  RANKING  🏆")
        title.setFont(QFont("Arial", 36, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("color: #fca311; background: transparent;")
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(25)
        shadow.setColor(QColor("#fca311"))
        shadow.setOffset(0, 0)
        title.setGraphicsEffect(shadow)
        layout.addWidget(title)

        subtitle = QLabel("Os melhores jogadores do Show do Gugão")
        subtitle.setFont(QFont("Arial", 14))
        subtitle.setAlignment(Qt.AlignCenter)
        subtitle.setStyleSheet("color: #aabbdd; background: transparent;")
        layout.addWidget(subtitle)

        layout.addSpacing(15)

        # Tabela de ranking (dentro de ScrollArea)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("""
            QScrollArea {
                background: transparent;
                border: none;
            }
            QScrollArea > QWidget > QWidget {
                background: transparent;
            }
            QScrollBar:vertical {
                background: #0a0a20;
                width: 10px;
                border-radius: 5px;
            }
            QScrollBar::handle:vertical {
                background: #3355aa;
                border-radius: 5px;
                min-height: 30px;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                height: 0;
            }
        """)
        self.ranking_table = RankingTableWidget()
        scroll.setWidget(self.ranking_table)
        layout.addWidget(scroll, stretch=1)

        layout.addSpacing(15)

        # Botão Voltar
        btn_row = QHBoxLayout()
        btn_row.setAlignment(Qt.AlignCenter)
        btn_back = NeonButton("⬅  VOLTAR")
        btn_back.setMinimumWidth(220)
        btn_back.clicked.connect(back_callback)
        btn_row.addWidget(btn_back)
        layout.addLayout(btn_row)

        layout.addSpacing(10)

    def set_ranking(self, data):
        self.ranking_table.set_ranking(data)
