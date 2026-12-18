import os

# Wyznaczenie bezwzględnej ścieżki do katalogu z kodem źródłowym
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Bezwzględna ścieżka do katalogu z plikami JSON
FOLDER_BAZ = os.path.join(BASE_DIR, "bazy_pytan")