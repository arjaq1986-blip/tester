import sys
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from storage import DatabaseManager
from quiz_engine import QuizEngine
from ai_service import AIService
from ui import UI

def main():
    db_manager = DatabaseManager()
    db_manager.automatyczne_ladowanie_na_start()

    ai_service = AIService()
    quiz_engine = QuizEngine(db_manager)
    ui = UI(db_manager, ai_service)

    while True:
        wybor = ui.pokaz_menu_glowne()

        if wybor == "6":
            print("\nDo zobaczenia! Powodzenia na egzaminie.")
            sys.exit()

        if wybor == "5":
            ui.panel_logowania_ai()
            continue

        if wybor == "4":
            ui.kreator_bazy_ai()
            continue

        if wybor == "3":
            ui.zarzadzaj_bazami_ui()
            continue

        if not db_manager.aktualna_baza:
            print("\n🔴 Baza pytań jest całkowicie pusta!")
            print(f"Wgraj pliki .json do folderu '{db_manager.folder_baz}', użyj kreatora AI [4] lub załaduj pliki opcją [3].")
            continue

        if wybor == "1":
            print(f"\n📋 Uruchamiam TRYB PO KOLEI. Przechodzimy przez {len(db_manager.aktualna_baza)} pytań...")
            pula = quiz_engine.przygotuj_pule("1")
        else:
            print(f"\n🎲 TRYB LOSOWY. Dostępnych pytań w połączonej bazie: {len(db_manager.aktualna_baza)}.")
            ilosc = ui.pobierz_ilosc_pytan_losowych(len(db_manager.aktualna_baza))
            pula = quiz_engine.przygotuj_pule("2", ilosc)
            print(f"\nWylosowano {len(pula)} pytań. Zaczynamy sprawdzian!")

        # Główna pętla testu wraz z opcją powtarzania błędów w pętli
        while pula:
            wynik = quiz_engine.przeprowadz_test(pula)

            if wynik["przerwano"]:
                break

            ui.podsumowanie_testu(wynik["punkty"], wynik["razem"])

            # Obsługa powtórki błędnych pytań
            if wynik["bledne_pytania"]:
                if ui.zapytaj_o_powtorke_blednych():
                    print(f"\n🔄 Uruchamiam powtórkę {len(wynik['bledne_pytania'])} błędnych pytań...")
                    pula = wynik["bledne_pytania"]
                    continue
            
            input("\nWciśnij klawisz ENTER, aby przejść do menu głównego...")
            break

if __name__ == "__main__":
    main()