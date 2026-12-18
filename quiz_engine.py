import random

class QuizEngine:
    def __init__(self, db_manager):
        self.db_manager = db_manager

    def przygotuj_pule(self, tryb, ilosc_losowa=None):
        baza = list(self.db_manager.aktualna_baza)
        if tryb == "1":
            baza.sort(key=lambda x: x.get("id", 0))
            return baza
        elif tryb == "2" and ilosc_losowa:
            return random.sample(baza, ilosc_losowa)
        return baza

    def _okresl_typ_pytania(self, p):
        """Mechanizm wstecznej kompatybilności dla starszych baz danych."""
        typ = p.get("typ")
        if not typ:
            if "opcje" in p:
                if isinstance(p.get("poprawna"), list):
                    return "wielokrotny"
                return "jednokrotny"
            return "otwarte"
        return typ

    def przeprowadz_test(self, pula_pytan):
        punkty = 0
        licznik = 0
        przerwano = False
        bledne_pytania = []

        print("Wpisz odpowiednią literę/litery (np. A, C) lub wpisz tekst dla pytań otwartych.")
        print("Wpisz 'wyjdz', aby w dowolnej chwili przerwać test.\n")

        for p in pula_pytan:
            licznik += 1
            typ_pytania = self._okresl_typ_pytania(p)
            
            print("-" * 60)
            tag_typu = "[JEDNOKROTNE]" if typ_pytania == "jednokrotny" else "[WIELOKROTNE]" if typ_pytania == "wielokrotny" else "[OTWARTE]"
            print(f"Pytanie {licznik}/{len(pula_pytan)} {tag_typu} (ID: {p.get('id', 'brak')})")
            print(p["pytanie"])
            
            # --- ZAMKNIĘTE ---
            if typ_pytania in ["jednokrotny", "wielokrotny"]:
                for klucz, tresc in p["opcje"].items():
                    print(f"  {klucz}. {tresc}")
                
                dozwolone_klucze = list(p["opcje"].keys())
                
                while True:
                    if typ_pytania == "jednokrotny":
                        odp_raw = input("\nTwoja odpowiedź (np. A): ").strip().upper()
                    else:
                        odp_raw = input("\nTwoja odpowiedź (np. A, C): ").strip().upper()

                    if odp_raw == "WYJDZ":
                        przerwano = True
                        break

                    if typ_pytania == "jednokrotny":
                        if odp_raw in dozwolone_klucze:
                            odpowiedz = odp_raw
                            break
                        print(f"Nieprawidłowy znak! Wybierz jedną z: {', '.join(dozwolone_klucze)}.")
                    
                    elif typ_pytania == "wielokrotny":
                        # Parsowanie odpowiedzi w stylu "A, C" lub "AC" lub "a c"
                        wybrane = [x for x in odp_raw.replace(',', ' ').split() if x in dozwolone_klucze]
                        if wybrane:
                            odpowiedz = wybrane
                            break
                        print(f"Błędny format! Wybierz poprawne opcje z: {', '.join(dozwolone_klucze)}")

                if przerwano: break

                # Weryfikacja dla zamkniętych
                if typ_pytania == "jednokrotny":
                    czy_poprawne = (odpowiedz == p["poprawna"])
                else:
                    czy_poprawne = (set(odpowiedz) == set(p["poprawna"]))

                if czy_poprawne:
                    print("🟢 DOBRZE!")
                    punkty += 1
                else:
                    popr_wyswietl = p['poprawna'] if typ_pytania == "jednokrotny" else ', '.join(p['poprawna'])
                    print(f"🔴 BŁĄD. Prawidłowa odpowiedź to: {popr_wyswietl}")
                    if p not in bledne_pytania:
                        bledne_pytania.append(p)

            # --- OTWARTE ---
            elif typ_pytania == "otwarte":
                odp_raw = input("\nWpisz swoją odpowiedź (lub 'wyjdz'): ").strip()
                if odp_raw.upper() == "WYJDZ":
                    przerwano = True
                    break
                
                print(f"\n💡 Wzorcowa odpowiedź / klucz:\n{p['poprawna']}\n")
                
                while True:
                    samoocena = input("Czy Twoja odpowiedź wyczerpuje klucz? Zaliczyć punkt? (t/n): ").strip().lower()
                    if samoocena in ['t', 'n']:
                        break
                
                if samoocena == 't':
                    print("🟢 DOBRZE (zaliczone przez użytkownika)!")
                    punkty += 1
                else:
                    print("🔴 Oznaczone jako do poprawy/powtórki.")
                    if p not in bledne_pytania:
                        bledne_pytania.append(p)

            print(f"Bieżący wynik: {punkty}/{licznik}")

        if przerwano:
            print(f"\nPrzerwano test. Wynik cząstkowy: {punkty}/{licznik - 1}")

        return {
            "punkty": punkty,
            "razem": len(pula_pytan) if not przerwano else (licznik - 1),
            "licznik": licznik,
            "przerwano": przerwano,
            "bledne_pytania": bledne_pytania
        }
