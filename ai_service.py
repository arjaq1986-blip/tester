import os
import json
from google import genai
from config import FOLDER_BAZ

API_KEY_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".gemini_key")

class AIService:
    def __init__(self):
        self.api_key = self._load_api_key()

    def _load_api_key(self):
        if os.path.exists(API_KEY_FILE):
            try:
                with open(API_KEY_FILE, "r", encoding="utf-8") as f:
                    return f.read().strip()
            except Exception:
                pass
        return None

    def save_api_key(self, key):
        self.api_key = key.strip()
        with open(API_KEY_FILE, "w", encoding="utf-8") as f:
            f.write(self.api_key)

    def is_logged_in(self):
        return bool(self.api_key)

    def generuj_baze_pytan(self, stanowisko, miejsce, opis, liczba_pytan, typ_wybor, liczba_opcji):
        if not self.api_key:
            raise ValueError("Brak klucza API Gemini. Zaloguj się w menu głównym.")

        client = genai.Client(api_key=self.api_key)

        typ_opis = {
            "1": "TYLKO jednokrotnego wyboru (jedna poprawna odpowiedź)",
            "2": "TYLKO wielokrotnego wyboru (co najmniej dwie poprawne odpowiedzi)",
            "3": "TYLKO otwarte (wymagające opisowej odpowiedzi, bez opcji do wyboru)",
            "4": "MIESZANE (uwzględnij pytania jednokrotnego wyboru, wielokrotnego wyboru oraz otwarte w losowych proporcjach)"
        }

        # Dynamiczny dobór liter do JSON-a w zależności od wybranej liczby opcji (np. 4 to A, B, C, D)
        opcje_przyklad = {chr(65+i): f"Opcja {chr(65+i)}" for i in range(liczba_opcji)}
        
        prompt = f"""
        Jesteś profesjonalnym ekspertem ds. rekrutacji. Wygeneruj bazę dokładnie {liczba_pytan} pytań testowych.

        Kryteria stanowiska:
        - Stanowisko: {stanowisko}
        - Miejsce pracy: {miejsce}
        - Opis: {opis if opis else "Standardowe zadania dla tego stanowiska."}

        Wymagania testu:
        - Rodzaj pytań: {typ_opis[typ_wybor]}
        - Liczba wariantów odpowiedzi (dla pytań zamkniętych): {liczba_opcji} (od A do {chr(64 + liczba_opcji)}).

        Zwróć wynik WYŁĄCZNIE jako czystą tablicę JSON. 
        Struktura elementu musi wyglądać następująco w zależności od typu wygenerowanego pytania:

        Dla jednokrotnego wyboru:
        {{
          "id": 1,
          "typ": "jednokrotny",
          "pytanie": "Treść pytania...",
          "opcje": {json.dumps(opcje_przyklad, ensure_ascii=False)},
          "poprawna": "A"
        }}

        Dla wielokrotnego wyboru:
        {{
          "id": 2,
          "typ": "wielokrotny",
          "pytanie": "Treść pytania...",
          "opcje": {json.dumps(opcje_przyklad, ensure_ascii=False)},
          "poprawna": ["A", "C"]
        }}

        Dla pytań otwartych (WAŻNE: brak pola "opcje"):
        {{
          "id": 3,
          "typ": "otwarte",
          "pytanie": "Treść pytania...",
          "poprawna": "Wzorcowa odpowiedź, słowa kluczowe lub przepisy, które powinna zawierać odpowiedź kandydata."
        }}
        """

        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
        )

        tekst = response.text.strip()
        if tekst.startswith("```"):
            tekst = tekst.split("```")[1]
            if tekst.startswith("json"):
                tekst = tekst[4:].strip()
            tekst = tekst.strip("`").strip()

        dane_json = json.loads(tekst)
        return dane_json

    def zapisz_baze_do_pliku(self, dane_bazy, nazwa_pliku):
        if not nazwa_pliku.endswith(".json"):
            nazwa_pliku += ".json"
        
        sciezka = os.path.join(FOLDER_BAZ, nazwa_pliku)
        with open(sciezka, "w", encoding="utf-8") as f:
            json.dump(dane_bazy, f, ensure_ascii=False, indent=4)
        return sciezka
