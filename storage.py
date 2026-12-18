import os
import json
from config import FOLDER_BAZ

class DatabaseManager:
    def __init__(self, folder_baz=FOLDER_BAZ):
        self.folder_baz = folder_baz
        self.aktualna_baza = []
        self.aktywne_pliki = []
        self.przygotuj_folder()

    def przygotuj_folder(self):
        """Tworzy katalog na bazy, jeśli jeszcze nie istnieje."""
        if not os.path.exists(self.folder_baz):
            os.makedirs(self.folder_baz, exist_ok=True)

    def pobierz_dostepne_pliki(self):
        """Zwraca listę wszystkich plików .json w folderze baz."""
        if not os.path.exists(self.folder_baz):
            return []
        return [p for p in os.listdir(self.folder_baz) if p.lower().endswith('.json')]

    def wczytaj_wybrane_bazy(self, lista_plikow):
        """Wczytuje i łączy wybrane pliki JSON w jedną bazę w pamięci."""
        tymczasowa_baza = []
        udane_pliki = []

        for plik in lista_plikow:
            sciezka = os.path.join(self.folder_baz, plik)
            try:
                with open(sciezka, 'r', encoding='utf-8') as f:
                    dane = json.load(f)
                    if isinstance(dane, list):
                        tymczasowa_baza.extend(dane)
                        udane_pliki.append(plik)
            except Exception as e:
                print(f"🔴 Błąd odczytu pliku {plik}: {e}")

        if tymczasowa_baza:
            self.aktualna_baza = tymczasowa_baza
            self.aktywne_pliki = udane_pliki
            return True
        return False

    def automatyczne_ladowanie_na_start(self):
        """Wczytuje automatycznie wszystkie pliki .json znalezione w folderze."""
        pliki = self.pobierz_dostepne_pliki()
        if pliki:
            self.wczytaj_wybrane_bazy(pliki)