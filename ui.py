import os

class UI:
    def __init__(self, db_manager, ai_service):
        self.db_manager = db_manager
        self.ai_service = ai_service

    def pokaz_menu_glowne(self):
        wyswietl_pliki = ", ".join(self.db_manager.aktywne_pliki) if self.db_manager.aktywne_pliki else "BRAK!"
        status_ai = "🟢 Zalogowany" if self.ai_service.is_logged_in() else "🔴 Niezalogowany (Brak klucza API)"
        
        print("\n" + "=" * 60)
        print("      ASYSTENT REKRUTACJI: SYSTEM MULTI-TESTÓW URZĘDOWYCH")
        print(f"  Załadowane pliki: {wyswietl_pliki}")
        print(f"  Łączna ilość pytań w pamięci: {len(self.db_manager.aktualna_baza)}")
        print(f"  Status AI (Gemini): {status_ai}")
        print("=" * 60)
        print("WYBIERZ OPCJĘ:")
        print("  [1] Tryb po kolei (pełna baza pytań jedno po drugim)")
        print("  [2] Tryb losowy (kontrolowana liczba pytań z puli)")
        print("  [3] Zarządzaj bazami pytań (wybierz / połącz pliki)")
        print("  [4] 🤖 Wygeneruj nową bazę pytań za pomocą AI (Kreator)")
        print("  [5] 🔑 Zaloguj / Zmień klucz API Gemini")
        print("  [6] Wyjście z programu")
        print("=" * 60)

        while True:
            wybor = input("Twój wybór (1-6): ").strip()
            if wybor in ["1", "2", "3", "4", "5", "6"]:
                return wybor
            print("Niepoprawny wybór! Wpisz cyfrę od 1 do 6.")

    def panel_logowania_ai(self):
        print("\n" + "-" * 50)
        print("🔑 KONFIGURACJA DOSTĘPU DO GEMINI API")
        print("-" * 50)
        print("Aby korzystać z generatora AI, musisz podać swój klucz API Gemini (Google AI Studio).")
        
        obecny = "Ustawiony" if self.ai_service.is_logged_in() else "Brak"
        print(f"Aktualny status klucza: {obecny}")
        
        klucz = input("\nWpisz swój klucz API (lub wciśnij Enter, aby anulować): ").strip()
        if klucz:
            self.ai_service.save_api_key(klucz)
            print("🟢 Pomyślnie zapisano klucz API Gemini!")
        input("\nWciśnij ENTER, aby wrócić do menu...")

    def kreator_bazy_ai(self):
        if not self.ai_service.is_logged_in():
            print("\n🔴 Musisz najpierw zalogować się do Gemini (opcja [5] w menu), aby użyć AI!")
            input("Wciśnij ENTER, aby wrócić do menu...")
            return

        print("\n" + "=" * 60)
        print("         KREATOR BAZY PYTAŃ WSPOMAGANY PRZEZ AI")
        print("=" * 60)
        
        stanowisko = input("1. Jakie to stanowisko? (np. Inspektor ds. zamówień publicznych): ").strip()
        if not stanowisko: return

        miejsce = input("2. Gdzie jest miejsce pracy? (np. Urząd Miejski w Warszawie): ").strip()
        if not miejsce: miejsce = "Urząd / Instytucja publiczna"

        opis = input("3. Opis stanowiska / dodatkowe wymagania (opcjonalnie): ").strip()
        
        while True:
            try:
                liczba = int(input("4. Ile pytań wygenerować? (np. 10): ").strip())
                if 1 <= liczba <= 50: break
                print("Wpisz liczbę z zakresu od 1 do 50.")
            except ValueError:
                print("Wpisz poprawną liczbę całkowitą.")

        print("\n5. Wybierz rodzaj pytań do wygenerowania:")
        print("   [1] Tylko jednokrotnego wyboru")
        print("   [2] Tylko wielokrotnego wyboru")
        print("   [3] Tylko otwarte (opisowe)")
        print("   [4] Mieszane (wszystkie typy w jednym teście)")
        
        while True:
            typ_wybor = input("Twój wybór (1-4): ").strip()
            if typ_wybor in ["1", "2", "3", "4"]: break
            print("Wybierz 1, 2, 3 lub 4.")

        liczba_opcji = 0
        if typ_wybor in ["1", "2", "4"]:
            while True:
                try:
                    liczba_opcji = int(input("\n6. Ile wariantów odpowiedzi do wyboru? (np. 4 dla A, B, C, D): ").strip())
                    if 2 <= liczba_opcji <= 8: break
                    print("Zalecana liczba wariantów to od 2 do 8.")
                except ValueError:
                    print("Wpisz poprawną liczbę.")

        print("\n⏳ Trwa generowanie pytań przez model Gemini. Proszę czekać...")
        try:
            nowa_baza = self.ai_service.generuj_baze_pytan(stanowisko, miejsce, opis, liczba, typ_wybor, liczba_opcji)
            print(f"🟢 Sukces! AI wygenerowało {len(nowa_baza)} pytań.")
            
            nazwa_pliku = input("Podaj nazwę pliku dla nowej bazy (np. urzad_zamowienia.json): ").strip()
            if not nazwa_pliku: nazwa_pliku = "baza_ai_rekrutacja.json"
                
            sciezka = self.ai_service.zapisz_baze_do_pliku(nowa_baza, nazwa_pliku)
            print(f"📁 Baza została pomyślnie zapisana w: {sciezka}")
            
            self.db_manager.wczytaj_wybrane_bazy([os.path.basename(sciezka)])
            print("🚀 Nowa baza została automatycznie aktywowana w sesji!")

        except Exception as e:
            print(f"🔴 Wystąpił błąd podczas komunikacji z AI lub zapisu: {e}")

        input("\nWciśnij ENTER, aby wrócić do menu głównego...")

    def zarzadzaj_bazami_ui(self):
        print("\n" + "-" * 50)
        print(f"📁 Pliki konfiguracyjne w folderze '{self.db_manager.folder_baz}':")

        pliki = self.db_manager.pobierz_dostepne_pliki()
        if not pliki:
            print("🔴 Brak plików .json w folderze baz!")
            input("Wciśnij ENTER, aby wrócić do menu...")
            return

        for idx, plik in enumerate(pliki, 1):
            oznacz = "[AKTYWNY]" if plik in self.db_manager.aktywne_pliki else ""
            print(f"  [{idx}] {plik} {oznacz}")
        print("-" * 50)
        
        while True:
            wybor = input("Wybierz numery oddzielone przecinkiem (lub Enter, by anulować): ").strip()
            if not wybor: break
            try:
                numery = [int(n.strip()) - 1 for n in wybor.split(",") if n.strip()]
                wybrane_pliki = [pliki[i] for i in numery if 0 <= i < len(pliki)]
                if not wybrane_pliki: continue

                if self.db_manager.wczytaj_wybrane_bazy(wybrane_pliki):
                    print(f"\n🟢 Pomyślnie załadowano bazy: {', '.join(self.db_manager.aktywne_pliki)}")
                    input("Wciśnij ENTER, aby wrócić do menu...")
                    break
            except (ValueError, IndexError):
                print("Wpisz poprawne liczby (np. 1, 3).")

    def pobierz_ilosc_pytan_losowych(self, max_pytan):
        while True:
            try:
                ilosc = int(input(f"Ile pytań chcesz wylosować? (1-{max_pytan}): ").strip())
                if 1 <= ilosc <= max_pytan: return ilosc
                print(f"Wpisz wartość od 1 do {max_pytan}!")
            except ValueError:
                print("To nie jest poprawna liczba całkowita!")

    def podsumowanie_testu(self, punkty, razem):
        print("\n" + "=" * 60)
        print("                      KONIEC TESTU")
        print("=" * 60)
        procent = (punkty / razem) * 100 if razem > 0 else 0
        print(f"Wynik końcowy: {punkty}/{razem} ({procent:.1f}%)")
        print("=" * 60)

    def zapytaj_o_powtorke_blednych(self):
        wybor = input("\n🔄 Czy chcesz powtórzyć pytania, na które odpowiedziałeś błędnie/nie w pełni? (t/n): ").strip().lower()
        return wybor == 't'
