"""
ui_components.py - Componentes visuais customizados para o Show do Gugão.
Recria o visual de game show televisivo com estilo neon/azul/dourado.
"""

from PySide6.QtWidgets import (
    QPushButton, QLabel, QWidget, QVBoxLayout, QHBoxLayout, QFrame,
    QGraphicsDropShadowEffect, QSizePolicy, QSlider, QLineEdit, QScrollArea
)
from PySide6.QtCore import Qt, QSize, QPropertyAnimation, QEasingCurve, Property, QRect, Signal
from PySide6.QtGui import (
    QFont, QCursor, QPainter, QColor, QLinearGradient, QPen, QBrush,
    QRadialGradient, QPainterPath, QFontMetrics
)


# =============================================================================
# Botão de Opção de Resposta (estilo barra azul metálica do Show do Milhão)
# =============================================================================
class OptionButton(QPushButton):
    """Botão hexagonal estilizado para as alternativas de resposta."""

    STYLE_NORMAL = "normal"
    STYLE_SELECTED = "selected"
    STYLE_CORRECT = "correct"
    STYLE_INCORRECT = "incorrect"
    STYLE_DISABLED = "disabled_custom"

    def __init__(self, letter, text="", parent=None):
        super().__init__(parent)
        self.letter = letter
        self.option_text = text
        self._style_state = self.STYLE_NORMAL
        self.setCursor(QCursor(Qt.PointingHandCursor))
        self.setMinimumHeight(55)
        self.setMaximumHeight(65)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

    def set_option_text(self, text):
        self.option_text = text
        self.update()

    def set_style_state(self, state):
        self._style_state = state
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        w = self.width()
        h = self.height()
        arrow_w = 20  # largura da ponta hexagonal

        # Cores baseadas no estado
        if self._style_state == self.STYLE_SELECTED:
            grad_top = QColor("#c8820a")
            grad_bot = QColor("#fca311")
            border_color = QColor("#ffffff")
            text_color = QColor("#000000")
            letter_bg = QColor("#a06800")
        elif self._style_state == self.STYLE_CORRECT:
            grad_top = QColor("#00aa00")
            grad_bot = QColor("#00dd00")
            border_color = QColor("#ffffff")
            text_color = QColor("#ffffff")
            letter_bg = QColor("#008800")
        elif self._style_state == self.STYLE_INCORRECT:
            grad_top = QColor("#aa0000")
            grad_bot = QColor("#dd0000")
            border_color = QColor("#ffffff")
            text_color = QColor("#ffffff")
            letter_bg = QColor("#880000")
        elif self._style_state == self.STYLE_DISABLED:
            grad_top = QColor("#1a1a2e")
            grad_bot = QColor("#16213e")
            border_color = QColor("#333355")
            text_color = QColor("#555577")
            letter_bg = QColor("#111122")
        else:
            # NORMAL - azul profundo com borda brilhante
            grad_top = QColor("#000033")
            grad_bot = QColor("#000066")
            border_color = QColor("#0066ff")
            text_color = QColor("#ffffff")
            letter_bg = QColor("#001144")

            # Hover
            if self.underMouse() and self.isEnabled():
                grad_top = QColor("#001155")
                grad_bot = QColor("#002299")
                border_color = QColor("#00aaff")

        # Forma hexagonal (barra com pontas)
        path = QPainterPath()
        path.moveTo(arrow_w, 2)
        path.lineTo(w - arrow_w, 2)
        path.lineTo(w - 2, h / 2)
        path.lineTo(w - arrow_w, h - 2)
        path.lineTo(arrow_w, h - 2)
        path.lineTo(2, h / 2)
        path.closeSubpath()

        # Gradiente de fundo
        gradient = QLinearGradient(0, 0, 0, h)
        gradient.setColorAt(0, grad_top)
        gradient.setColorAt(1, grad_bot)
        painter.setBrush(QBrush(gradient))
        painter.setPen(QPen(border_color, 2.5))
        painter.drawPath(path)

        # Área da letra (lado esquerdo)
        letter_path = QPainterPath()
        letter_rect_w = 50
        letter_path.moveTo(arrow_w, 5)
        letter_path.lineTo(arrow_w + letter_rect_w, 5)
        letter_path.lineTo(arrow_w + letter_rect_w, h - 5)
        letter_path.lineTo(arrow_w, h - 5)
        letter_path.lineTo(5, h / 2)
        letter_path.closeSubpath()
        painter.setBrush(QBrush(letter_bg))
        painter.setPen(Qt.NoPen)
        painter.drawPath(letter_path)

        # Letra (A, B, C, D) em dourado
        painter.setPen(QColor("#fca311") if self._style_state == self.STYLE_NORMAL else text_color)
        font_letter = QFont("Arial", 16, QFont.Bold)
        painter.setFont(font_letter)
        painter.drawText(QRect(arrow_w, 0, letter_rect_w, h), Qt.AlignCenter, self.letter)

        # Texto da opção
        painter.setPen(text_color)
        font_text = QFont("Arial", 13, QFont.Bold)
        painter.setFont(font_text)
        text_x = arrow_w + letter_rect_w + 10
        text_rect = QRect(text_x, 0, w - text_x - arrow_w - 10, h)
        painter.drawText(text_rect, Qt.AlignVCenter | Qt.AlignLeft, self.option_text)

        painter.end()

    def enterEvent(self, event):
        self.update()
        super().enterEvent(event)

    def leaveEvent(self, event):
        self.update()
        super().leaveEvent(event)


# =============================================================================
# Painel da Escada de Prêmios (lado esquerdo)
# =============================================================================
class PrizeLadderWidget(QWidget):
    """Painel lateral com a escada de prêmios (níveis 1 a 20)."""

    def __init__(self, prizes, parent=None):
        super().__init__(parent)
        self.prizes = prizes  # lista de 20 valores
        self.current_level = 1
        self.setFixedWidth(185)
        self.setMinimumHeight(400)

    def set_level(self, level):
        self.current_level = level
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        w = self.width()
        h = self.height()

        # Fundo semitransparente
        painter.setBrush(QBrush(QColor(0, 0, 30, 200)))
        painter.setPen(QPen(QColor("#1a3a6a"), 2))
        painter.drawRoundedRect(2, 2, w - 4, h - 4, 12, 12)

        total = len(self.prizes)
        row_h = max(22, (h - 30) // total)
        start_y = h - 15

        font_num = QFont("Arial", 10, QFont.Bold)
        font_val = QFont("Arial", 10, QFont.Bold)

        for i in range(total):
            level = i + 1
            y = start_y - (i + 1) * row_h

            is_current = (level == self.current_level)
            is_passed = (level < self.current_level)

            if is_current:
                # Linha destacada: fundo dourado
                painter.setBrush(QBrush(QColor("#fca311")))
                painter.setPen(Qt.NoPen)
                painter.drawRoundedRect(8, y, w - 16, row_h - 2, 4, 4)
                painter.setPen(QColor("#000000"))
            elif is_passed:
                painter.setPen(QColor("#66aaff"))
            else:
                painter.setPen(QColor("#6688aa"))

            # Número do nível
            painter.setFont(font_num)
            painter.drawText(QRect(12, y, 30, row_h), Qt.AlignVCenter | Qt.AlignRight, str(level))

            # Valor
            value_str = f"R$ {self.prizes[i]:,}".replace(",", ".")
            painter.setFont(font_val)
            if is_current:
                painter.setPen(QColor("#000000"))
            painter.drawText(QRect(48, y, w - 58, row_h), Qt.AlignVCenter | Qt.AlignLeft, value_str)

        painter.end()


# =============================================================================
# Painel de Ajuda (Pulos, Eliminar, Prêmio) - lado direito
# =============================================================================
class HelpPanelWidget(QWidget):
    """Card individual de ajuda (Pulos, Eliminar 2, Prêmio) com ícone e contador."""

    def __init__(self, title, icon_text, value_text, accent_color="#0077ff", parent=None):
        super().__init__(parent)
        self.title = title
        self.icon_text = icon_text
        self.value_text = value_text
        self.accent_color = accent_color
        self.setFixedHeight(80)
        self.setMinimumWidth(160)

    def set_value(self, val):
        self.value_text = val
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        w = self.width()
        h = self.height()

        # Fundo com borda arredondada
        gradient = QLinearGradient(0, 0, 0, h)
        gradient.setColorAt(0, QColor(10, 15, 40, 220))
        gradient.setColorAt(1, QColor(5, 10, 30, 240))
        painter.setBrush(QBrush(gradient))
        painter.setPen(QPen(QColor(self.accent_color), 2))
        painter.drawRoundedRect(2, 2, w - 4, h - 4, 12, 12)

        # Ícone (emoji/texto grande à esquerda)
        painter.setPen(QColor(self.accent_color))
        icon_font = QFont("Arial", 22, QFont.Bold)
        painter.setFont(icon_font)
        painter.drawText(QRect(8, 0, 45, h), Qt.AlignCenter, self.icon_text)

        # Título
        painter.setPen(QColor("#cccccc"))
        title_font = QFont("Arial", 9, QFont.Bold)
        painter.setFont(title_font)
        painter.drawText(QRect(55, 8, w - 65, 20), Qt.AlignLeft | Qt.AlignVCenter, self.title.upper())

        # Valor grande
        painter.setPen(QColor("#ffffff"))
        val_font = QFont("Arial", 18, QFont.Bold)
        painter.setFont(val_font)
        painter.drawText(QRect(55, 30, w - 65, 40), Qt.AlignLeft | Qt.AlignVCenter, self.value_text)

        painter.end()


# =============================================================================
# Caixa de Pergunta (centro inferior)
# =============================================================================
class QuestionBox(QWidget):
    """Caixa de pergunta com estilo de game show."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.question_text = ""
        self.setMinimumHeight(70)
        self.setMaximumHeight(90)

    def set_question(self, text):
        self.question_text = text
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        w = self.width()
        h = self.height()

        # Fundo
        gradient = QLinearGradient(0, 0, 0, h)
        gradient.setColorAt(0, QColor("#0a0a30"))
        gradient.setColorAt(0.5, QColor("#0d1040"))
        gradient.setColorAt(1, QColor("#0a0a30"))
        painter.setBrush(QBrush(gradient))
        painter.setPen(QPen(QColor("#3366cc"), 3))
        painter.drawRoundedRect(3, 3, w - 6, h - 6, 15, 15)

        # Inner glow
        painter.setPen(QPen(QColor(50, 100, 255, 40), 1))
        painter.setBrush(Qt.NoBrush)
        painter.drawRoundedRect(6, 6, w - 12, h - 12, 12, 12)

        # Texto
        painter.setPen(QColor("#ffffff"))
        font = QFont("Arial", 16, QFont.Bold)
        painter.setFont(font)
        painter.drawText(QRect(20, 0, w - 40, h), Qt.AlignCenter | Qt.TextWordWrap, self.question_text)

        painter.end()


# =============================================================================
# Balão de Fala do Apresentador
# =============================================================================
class SpeechBubble(QWidget):
    """Balão de fala amarelo/dourado do apresentador."""

    def __init__(self, text="", parent=None):
        super().__init__(parent)
        self._text = text
        self.setMinimumHeight(60)
        self.setMaximumHeight(90)

    def set_text(self, text):
        self._text = text
        self.update()

    def text(self):
        return self._text

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        w = self.width()
        h = self.height()
        tail_h = 12

        # Corpo do balão
        body_rect = QRect(4, 4, w - 8, h - tail_h - 4)
        gradient = QLinearGradient(0, 0, 0, body_rect.height())
        gradient.setColorAt(0, QColor("#ffd966"))
        gradient.setColorAt(1, QColor("#f0a500"))
        painter.setBrush(QBrush(gradient))
        painter.setPen(QPen(QColor("#cc8800"), 2))
        painter.drawRoundedRect(body_rect, 15, 15)

        # Cauda (triângulo apontando para baixo)
        tail = QPainterPath()
        cx = w // 2
        tail.moveTo(cx - 12, h - tail_h - 2)
        tail.lineTo(cx, h - 2)
        tail.lineTo(cx + 12, h - tail_h - 2)
        painter.setBrush(QBrush(QColor("#f0a500")))
        painter.setPen(QPen(QColor("#cc8800"), 2))
        painter.drawPath(tail)

        # Texto
        painter.setPen(QColor("#1a1a00"))
        font = QFont("Arial", 11, QFont.Bold)
        painter.setFont(font)
        painter.drawText(body_rect, Qt.AlignCenter | Qt.TextWordWrap, self._text)

        painter.end()


# =============================================================================
# Botão genérico com estilo Neon (para menus, Jogar, etc.)
# =============================================================================
class NeonButton(QPushButton):
    """Botão estilizado com gradiente azul/dourado para menus."""

    def __init__(self, text, parent=None):
        super().__init__(text, parent)
        self.setCursor(QCursor(Qt.PointingHandCursor))
        self.setMinimumHeight(55)
        self.setFont(QFont("Arial", 15, QFont.Bold))
        self.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #1a1a50, stop:0.5 #0d0d40, stop:1 #1a1a50);
                color: #fca311;
                border: 2px solid #3355aa;
                border-radius: 28px;
                padding: 12px 40px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #2a2a70, stop:0.5 #1a1a60, stop:1 #2a2a70);
                border: 2px solid #fca311;
                color: #ffffff;
            }
            QPushButton:pressed {
                background: #fca311;
                color: #000;
                border: 2px solid #fff;
            }
            QPushButton:disabled {
                background: #111122;
                color: #444;
                border: 2px solid #222244;
            }
        """)


# =============================================================================
# Controle de Volume
# =============================================================================
class VolumeControlWidget(QWidget):
    """Widget compacto de controle de volume com slider, botões +/- e ícone de alto-falante."""

    volumeChanged = Signal(float)  # Emite valor entre 0.0 e 1.0

    def __init__(self, initial_volume=0.7, parent=None):
        super().__init__(parent)
        self._volume = initial_volume
        self._muted = False
        self._pre_mute_volume = initial_volume
        self.setFixedHeight(50)
        self.setMaximumWidth(280)
        self.setup_ui()

    def setup_ui(self):
        layout = QHBoxLayout()
        layout.setContentsMargins(8, 4, 8, 4)
        layout.setSpacing(6)
        self.setLayout(layout)

        # Estilo geral do container
        self.setStyleSheet("""
            VolumeControlWidget {
                background: rgba(5, 10, 30, 200);
                border: 1px solid #1a3a6a;
                border-radius: 12px;
            }
        """)

        # Botão de alto-falante (mute toggle)
        self.btn_speaker = QPushButton("🔊")
        self.btn_speaker.setFixedSize(36, 36)
        self.btn_speaker.setCursor(QCursor(Qt.PointingHandCursor))
        self.btn_speaker.setStyleSheet("""
            QPushButton {
                background: transparent;
                border: none;
                font-size: 18px;
                padding: 0;
            }
            QPushButton:hover {
                background: rgba(255, 255, 255, 15);
                border-radius: 8px;
            }
        """)
        self.btn_speaker.clicked.connect(self.toggle_mute)
        layout.addWidget(self.btn_speaker)

        # Botão diminuir volume
        self.btn_minus = QPushButton("−")
        self.btn_minus.setFixedSize(28, 28)
        self.btn_minus.setCursor(QCursor(Qt.PointingHandCursor))
        self.btn_minus.setFont(QFont("Arial", 14, QFont.Bold))
        self.btn_minus.setStyleSheet("""
            QPushButton {
                background: rgba(0, 50, 130, 120);
                color: #88aaff;
                border: 1px solid #3355aa;
                border-radius: 14px;
                padding: 0;
            }
            QPushButton:hover {
                background: rgba(0, 70, 180, 180);
                color: #ffffff;
                border: 1px solid #fca311;
            }
            QPushButton:pressed {
                background: #fca311;
                color: #000;
            }
        """)
        self.btn_minus.clicked.connect(self.decrease_volume)
        layout.addWidget(self.btn_minus)

        # Slider de volume
        self.slider = QSlider(Qt.Horizontal)
        self.slider.setRange(0, 100)
        self.slider.setValue(int(self._volume * 100))
        self.slider.setCursor(QCursor(Qt.PointingHandCursor))
        self.slider.setStyleSheet("""
            QSlider::groove:horizontal {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #0a0a30, stop:1 #1a1a50);
                height: 8px;
                border-radius: 4px;
                border: 1px solid #2244aa;
            }
            QSlider::sub-page:horizontal {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #fca311, stop:1 #ffcc00);
                height: 8px;
                border-radius: 4px;
            }
            QSlider::handle:horizontal {
                background: qradialgradient(cx:0.5, cy:0.5, radius:0.5,
                    fx:0.5, fy:0.3,
                    stop:0 #ffffff, stop:0.4 #fca311, stop:1 #c8820a);
                width: 18px;
                height: 18px;
                margin: -6px 0;
                border-radius: 9px;
                border: 2px solid #fca311;
            }
            QSlider::handle:horizontal:hover {
                border: 2px solid #ffffff;
                background: qradialgradient(cx:0.5, cy:0.5, radius:0.5,
                    fx:0.5, fy:0.3,
                    stop:0 #ffffff, stop:0.3 #ffdd44, stop:1 #fca311);
            }
        """)
        self.slider.valueChanged.connect(self._on_slider_changed)
        layout.addWidget(self.slider, stretch=1)

        # Botão aumentar volume
        self.btn_plus = QPushButton("+")
        self.btn_plus.setFixedSize(28, 28)
        self.btn_plus.setCursor(QCursor(Qt.PointingHandCursor))
        self.btn_plus.setFont(QFont("Arial", 14, QFont.Bold))
        self.btn_plus.setStyleSheet("""
            QPushButton {
                background: rgba(0, 50, 130, 120);
                color: #88aaff;
                border: 1px solid #3355aa;
                border-radius: 14px;
                padding: 0;
            }
            QPushButton:hover {
                background: rgba(0, 70, 180, 180);
                color: #ffffff;
                border: 1px solid #fca311;
            }
            QPushButton:pressed {
                background: #fca311;
                color: #000;
            }
        """)
        self.btn_plus.clicked.connect(self.increase_volume)
        layout.addWidget(self.btn_plus)

        # Label de porcentagem
        self.lbl_pct = QLabel(f"{int(self._volume * 100)}%")
        self.lbl_pct.setFixedWidth(38)
        self.lbl_pct.setAlignment(Qt.AlignCenter)
        self.lbl_pct.setFont(QFont("Arial", 10, QFont.Bold))
        self.lbl_pct.setStyleSheet("color: #fca311; background: transparent;")
        layout.addWidget(self.lbl_pct)

    def _on_slider_changed(self, value):
        self._volume = value / 100.0
        self._muted = (value == 0)
        self._update_ui()
        self.volumeChanged.emit(self._volume)

    def increase_volume(self):
        new_val = min(100, self.slider.value() + 10)
        self.slider.setValue(new_val)

    def decrease_volume(self):
        new_val = max(0, self.slider.value() - 10)
        self.slider.setValue(new_val)

    def toggle_mute(self):
        if self._muted:
            # Desmuta: restaura volume anterior
            self._muted = False
            self.slider.setValue(int(self._pre_mute_volume * 100))
        else:
            # Muta: salva volume atual e zera
            self._pre_mute_volume = self._volume
            self._muted = True
            self.slider.setValue(0)

    def _update_ui(self):
        pct = int(self._volume * 100)
        self.lbl_pct.setText(f"{pct}%")

        # Atualiza ícone do speaker
        if self._volume == 0 or self._muted:
            self.btn_speaker.setText("🔇")
        elif self._volume < 0.35:
            self.btn_speaker.setText("🔈")
        elif self._volume < 0.7:
            self.btn_speaker.setText("🔉")
        else:
            self.btn_speaker.setText("🔊")

    def get_volume(self):
        return self._volume

    def set_volume(self, vol):
        """Define o volume programaticamente (0.0 a 1.0)."""
        self.slider.setValue(int(vol * 100))


# =============================================================================
# Widget de Input de Nome do Jogador
# =============================================================================
class NameInputWidget(QWidget):
    """Campo de entrada de nome com estilo neon do jogo."""

    nameSubmitted = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(60)
        self.setMaximumWidth(450)
        self.setup_ui()

    def setup_ui(self):
        layout = QHBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)
        self.setLayout(layout)

        # Ícone
        icon = QLabel("🎮")
        icon.setFont(QFont("Arial", 22))
        icon.setFixedWidth(40)
        icon.setAlignment(Qt.AlignCenter)
        icon.setStyleSheet("background: transparent;")
        layout.addWidget(icon)

        # Campo de texto
        self.input = QLineEdit()
        self.input.setPlaceholderText("Digite seu nome...")
        self.input.setMaxLength(20)
        self.input.setFont(QFont("Arial", 16, QFont.Bold))
        self.input.setMinimumHeight(48)
        self.input.setStyleSheet("""
            QLineEdit {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #0a0a30, stop:1 #0d0d40);
                color: #ffffff;
                border: 2px solid #3355aa;
                border-radius: 24px;
                padding: 8px 20px;
                selection-background-color: #fca311;
                selection-color: #000;
            }
            QLineEdit:focus {
                border: 2px solid #fca311;
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #0d0d40, stop:1 #111155);
            }
            QLineEdit::placeholder {
                color: #556688;
            }
        """)
        self.input.returnPressed.connect(self._on_submit)
        layout.addWidget(self.input, stretch=1)

    def _on_submit(self):
        name = self.input.text().strip()
        if name:
            self.nameSubmitted.emit(name)

    def get_name(self):
        return self.input.text().strip()

    def clear(self):
        self.input.clear()

    def focus(self):
        self.input.setFocus()


# =============================================================================
# Widget de Vidas (corações)
# =============================================================================
class LivesWidget(QWidget):
    """Exibe as vidas restantes como corações."""

    def __init__(self, max_lives=3, parent=None):
        super().__init__(parent)
        self.max_lives = max_lives
        self.current_lives = max_lives
        self.setFixedHeight(45)
        self.setMinimumWidth(160)

    def set_lives(self, lives):
        self.current_lives = max(0, min(lives, self.max_lives))
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        w = self.width()
        h = self.height()

        # Fundo com borda
        gradient = QLinearGradient(0, 0, 0, h)
        gradient.setColorAt(0, QColor(10, 15, 40, 220))
        gradient.setColorAt(1, QColor(5, 10, 30, 240))
        painter.setBrush(QBrush(gradient))
        painter.setPen(QPen(QColor("#ff3366"), 2))
        painter.drawRoundedRect(2, 2, w - 4, h - 4, 12, 12)

        # Label "VIDAS"
        painter.setPen(QColor("#cccccc"))
        title_font = QFont("Arial", 9, QFont.Bold)
        painter.setFont(title_font)
        painter.drawText(QRect(10, 4, 50, 16), Qt.AlignLeft | Qt.AlignVCenter, "VIDAS")

        # Corações
        heart_font = QFont("Arial", 18)
        painter.setFont(heart_font)
        x_start = 12
        for i in range(self.max_lives):
            if i < self.current_lives:
                painter.setPen(QColor("#ff3366"))
                painter.drawText(QRect(x_start + i * 38, 16, 36, 28), Qt.AlignCenter, "❤️")
            else:
                painter.setPen(QColor("#333355"))
                painter.drawText(QRect(x_start + i * 38, 16, 36, 28), Qt.AlignCenter, "🖤")

        painter.end()


# =============================================================================
# Widget de Tabela de Ranking
# =============================================================================
class RankingTableWidget(QWidget):
    """Tabela de ranking pintada com estilo do jogo."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.ranking_data = []
        self.setMinimumHeight(200)

    def set_ranking(self, data):
        self.ranking_data = data[:20]  # Mostra top 20
        self.setMinimumHeight(max(200, 50 + len(self.ranking_data) * 38))
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        w = self.width()
        h = self.height()

        # Fundo
        painter.setBrush(QBrush(QColor(5, 8, 25, 230)))
        painter.setPen(QPen(QColor("#1a3a6a"), 2))
        painter.drawRoundedRect(2, 2, w - 4, h - 4, 15, 15)

        if not self.ranking_data:
            painter.setPen(QColor("#556688"))
            painter.setFont(QFont("Arial", 14))
            painter.drawText(QRect(0, 0, w, h), Qt.AlignCenter, "Nenhum jogador ainda!\nSeja o primeiro!")
            painter.end()
            return

        # Cabeçalho
        y = 15
        header_font = QFont("Arial", 10, QFont.Bold)
        painter.setFont(header_font)
        painter.setPen(QColor("#fca311"))
        painter.drawText(QRect(15, y, 40, 25), Qt.AlignCenter, "#")
        painter.drawText(QRect(55, y, 150, 25), Qt.AlignLeft | Qt.AlignVCenter, "JOGADOR")
        painter.drawText(QRect(w - 250, y, 80, 25), Qt.AlignCenter, "ACERTOS")
        painter.drawText(QRect(w - 170, y, 100, 25), Qt.AlignCenter, "PRÊMIO")
        painter.drawText(QRect(w - 70, y, 60, 25), Qt.AlignRight | Qt.AlignVCenter, "")

        # Linha separadora
        y += 28
        painter.setPen(QPen(QColor("#1a3a6a"), 1))
        painter.drawLine(15, y, w - 15, y)
        y += 5

        # Entradas do ranking
        row_font = QFont("Arial", 12, QFont.Bold)
        date_font = QFont("Arial", 9)

        medals = ["🥇", "🥈", "🥉"]

        for idx, entry in enumerate(self.ranking_data):
            row_y = y + idx * 38

            # Fundo alternado
            if idx % 2 == 0:
                painter.setBrush(QBrush(QColor(10, 15, 45, 100)))
            else:
                painter.setBrush(QBrush(QColor(15, 20, 55, 80)))
            painter.setPen(Qt.NoPen)
            painter.drawRoundedRect(10, row_y - 2, w - 20, 34, 6, 6)

            # Posição / Medalha
            painter.setFont(row_font)
            if idx < 3:
                painter.setPen(QColor("#fca311"))
                painter.drawText(QRect(15, row_y, 40, 30), Qt.AlignCenter, medals[idx])
            else:
                painter.setPen(QColor("#6688aa"))
                painter.drawText(QRect(15, row_y, 40, 30), Qt.AlignCenter, str(idx + 1))

            # Nome
            name = entry.get("name", "Anônimo")
            if idx < 3:
                painter.setPen(QColor("#ffffff"))
            else:
                painter.setPen(QColor("#aabbcc"))
            painter.drawText(QRect(55, row_y, 150, 30), Qt.AlignLeft | Qt.AlignVCenter, name)

            # Acertos
            score = entry.get("score", 0)
            painter.setPen(QColor("#00cc88"))
            painter.drawText(QRect(w - 250, row_y, 80, 30), Qt.AlignCenter, str(score))

            # Prêmio
            prize = entry.get("prize", 0)
            prize_str = f"R$ {prize:,}".replace(",", ".")
            painter.setPen(QColor("#fca311"))
            painter.drawText(QRect(w - 170, row_y, 100, 30), Qt.AlignCenter, prize_str)

            # Data
            date = entry.get("date", "")
            painter.setPen(QColor("#556688"))
            painter.setFont(date_font)
            painter.drawText(QRect(w - 70, row_y + 2, 60, 30), Qt.AlignRight | Qt.AlignVCenter, date)

        painter.end()

