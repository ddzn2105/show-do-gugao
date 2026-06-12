"""
paths.py - Utilitário para resolver caminhos de recursos.
Garante que o programa encontre imagens, sons e dados tanto
quando executado como script Python quanto como .exe (PyInstaller).
"""

import sys
import os


def resource_path(relative_path):
    """Retorna o caminho absoluto para recursos empacotados pelo PyInstaller ou em dev.
    
    Usado para arquivos somente-leitura que são empacotados dentro do .exe:
    imagens, sons, perguntas (questions.json).
    """
    if getattr(sys, 'frozen', False):
        # Executando como .exe empacotado
        base_path = sys._MEIPASS
    else:
        # Executando como script Python normal
        base_path = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_path, relative_path)


def writable_path(relative_path):
    """Retorna o caminho gravável (ao lado do .exe ou no diretório do script).
    
    Usado para arquivos que precisam ser escritos em tempo de execução,
    como ranking.json. Esses arquivos ficam ao lado do executável.
    """
    if getattr(sys, 'frozen', False):
        base_path = os.path.dirname(sys.executable)
    else:
        base_path = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_path, relative_path)
