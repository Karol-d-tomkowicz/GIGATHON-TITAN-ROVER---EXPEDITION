try:
    ##################################################
    # TITAN ROVER - EXPEDITION                       #
    # Symulator misji łazika na Tytanie (księżyc     #
    # Saturna). Cel: dotrzeć do źródła sygnału SOS. #
    ##################################################

    from random import choices, randint
    import json
    import os
    import time

    # -- Wczytanie konfiguracji ------------------------
    SCIEZKA = os.path.join(os.path.dirname(__file__), "config.json")
    try:
        with open(SCIEZKA, "r", encoding="utf-8") as f:
            CONFIG = json.load(f)
    except FileNotFoundError:
        print("BŁĄD: Brak pliku config.json!")
        exit(1)
    except json.JSONDecodeError:
        print("BŁĄD: Nieprawidłowy format config.json!")
        exit(1)

    # Stałe 
    W       = 90          # szerokość wydruku
    GRANICA = 20          # granica mapy (-20 do 20)
    MAX_KROKOW = 150      # limit kroków

    # Pomocnicze
    def linia(znak="─"):
        print(znak * W)

    def naglowek(tekst, znak="═"):
        linia(znak)
        print(tekst.center(W))
        linia(znak)

    def enter(prompt="[ ENTER → kontynuuj ]"):
        input(prompt.center(W))

    def pasek(wartosc, maksimum=100, dlugosc=20):
        wypelniony = int((wartosc / maksimum) * dlugosc)
        return "[" + "█" * wypelniony + "░" * (dlugosc - wypelniony) + f"] {wartosc}/{maksimum}"

    # ==================================================
    def instrukcja():
        print("\n" * 20)
        naglowek("★  TITAN ROVER — EXPEDITION  ★")
        print()
        print("  MISJA:".ljust(14) + "Dotrzyj do źródła sygnału SOS na powierzchni Tytana.")
        print("  ŚWIAT:".ljust(14) + f"Siatka współrzędnych X,Y w zakresie -{GRANICA} do +{GRANICA}.")
        print("  LIMIT:".ljust(14) + f"{MAX_KROKOW} kroków — po przekroczeniu misja kończy się porażką.")
        print()
        linia()
        print("  STEROWANIE:")
        print("    W = góra (północ)      A = lewo (zachód)")
        print("    S = dół  (południe)    D = prawo (wschód)")
        print("    R = ODPOCZYNEK  (+10 energii, -2 HP, brak ruchu)")
        print()
        print("  WARUNKI ZAKOŃCZENIA:")
        print("    ✓  Dotarcie do celu (SOS)       ✗  HP = 0 (zniszczenie łazika)")
        print("    ✗  Energia = 0 (unieruchomienie) ✗  Wyjście poza mapę")
        print("    ✗  Przekroczenie limitu kroków")
        print()
        linia()
        print("  ELEMENTY ŚWIATA (losowane na starcie):")
        print("    ⚠  Ruiny           — uszkodzenia struktury (-5 HP)")
        print("    ⚡ Stacja energii  — odzysk zasilania (+15 energii)")
        print("    ☢  Pole radiacyjne — zakłócenia systemów (-10 HP, -5 energii)")
        linia()
        print()

    # ==================================================
    def wczytaj_int(prompt, min_val, max_val, domyslna=None):
        """Wczytuje liczbę całkowitą z zakresu. Obsługuje Enter jako wartość domyślną."""
        while True:
            try:
                odp = input(f"{prompt}: ").strip()
                if odp == "" and domyslna is not None:
                    print(f"  → Przyjęto wartość domyślną: {domyslna}")
                    return domyslna
                v = int(odp)
                if min_val <= v <= max_val:
                    return v
                print(f"  ✗ Podaj liczbę od {min_val} do {max_val}.")
            except Exception:
                print(f"  ✗ Nieprawidłowe dane. Podaj liczbę od {min_val} do {max_val}.")

    # ==================================================
    def start_gry():
        print("\n" * 5)
        naglowek("KONFIGURACJA WYPRAWY", "─")
        print()

        # Nazwa łazika
        nazwa = None
        while nazwa is None:
            try:
                nazwa = input("Podaj nazwę łazika (5 - 15 znaków, domyślnie: lazik-01): ").strip()
                if nazwa == "":
                    nazwa = "lazik-01"
                elif len(nazwa) < 5:
                    print(f"  ✗ Za krótka ({len(nazwa)} znaków). Minimum 5.")
                    nazwa = None
                elif len(nazwa) > 15:
                    print(f"  ✗ Za długa ({len(nazwa)} znaków). Maksimum 15.")
                    nazwa = None
            except Exception:
                print("✗ Błąd wczytywania. Spróbuj ponownie.")

        # Pozycja startowa
        tryb = input("Losowy start? (t - TAK, inna wartość - NIE): ").strip().lower()
        if tryb == "t":
            sx = randint(-GRANICA, GRANICA)
            sy = randint(-GRANICA, GRANICA)
            print(f"  → Wylosowana pozycja startowa: ({sx}, {sy})")
        else:
            sx = wczytaj_int(f"  Współrzędna startowa X (od -{GRANICA} do {GRANICA}, ENTER=0)", -GRANICA, GRANICA, 0)
            sy = wczytaj_int(f"  Współrzędna startowa Y (od -{GRANICA} do {GRANICA}, ENTER=0)", -GRANICA, GRANICA, 0)

        # Zasoby startowe
        energia = wczytaj_int("Poziom startowy energii  (1–100, ENTER=100)", 1, 100, 100)
        hp      = wczytaj_int("Poziom startowy HP       (1–100, ENTER=100)", 1, 100, 100)

        # Poziom trudności
        print()
        linia()
        print("POZIOMY TRUDNOŚCI:")
        print("    1 = ŁATWY      2 = ŚREDNI      3 = TRUDNY      4 = MISTRZOWSKI")
        print()
        trudnosc_int = wczytaj_int("Wybierasz: (1–4, ENTER=2)", 1, 4, 2)
        nazwy = {1: "ŁATWY", 2: "ŚREDNI", 3: "TRUDNY", 4: "MISTRZOWSKI"}
        trudnosc = nazwy[trudnosc_int]

        print()
        linia()
        print(f"  Łazik: {nazwa}  |  Start: ({sx},{sy})  |  Energia: {energia}  |  HP: {hp}  |  Trudność: {trudnosc}")
        linia()
        enter()
        return nazwa, sx, sy, energia, hp, trudnosc

    # ==================================================
    def buduj_zdarzenia(trudnosc):
        """Buduje słowniki zdarzeń z pliku config.json."""
        cfg = CONFIG[trudnosc]

        pola = {}
        for z in CONFIG["zdarzenia_na_polu"]:
            pola[z["opis"]] = {
                "szansa":  cfg[z["klucz"]],
                "efekt":   z["efekt"],
                "wygrana": z["wygrana"]
            }
        suma_pol = sum(v["szansa"] for v in pola.values())
        pola["Pole jest puste i bezpieczne."] = {"szansa": 100 - suma_pol, "efekt": {}, "wygrana": False}

        losowe = {}
        for z in CONFIG["zdarzenia_losowe"]:
            losowe[z["opis"]] = {
                "szansa": cfg[z["klucz"]],
                "efekt":  z["efekt"]
            }
        suma_los = sum(v["szansa"] for v in losowe.values())
        losowe["Systemy wewnętrzne działają stabilnie."] = {"szansa": 100 - suma_los, "efekt": {}}

        return pola, losowe

    # ==================================================
    def wybierz_cel(x, y):
        print()
        print("WYBÓR CELU MISJI:")
        print("  1 = cel losowy (odległość ≥ 8 pól)")
        print("  2 = cel ręczny")
        wybor = input("Wybór (ENTER=losowy): ").strip()

        if wybor == "2":
            cx = wczytaj_int(f"CEL X (od -15 do 15)", -15, 15, 0)
            cy = wczytaj_int(f"CEL Y (od -15 do 15)", -15, 15, 0)
        else:
            while True:
                cx = randint(-15, 15)
                cy = randint(-15, 15)
                if abs(cx - x) + abs(cy - y) >= 8:
                    break

        print(f"  → Cel misji: (xx, xx) - ukryty  |  Dystans: {abs(cx-x)+abs(cy-y)} pól")
        return cx, cy

    # ==================================================
    def GRA(nazwa, x, y, energia, hp, trudnosc, krok):
        jak_zakonczone    = "NIEZNANE"
        przyczyna         = "Brak danych"
        najwazniejsze     = []
        dziennik          = []

        # Podsumowanie startowe
        print("\n" * 50)
        naglowek("PARAMETRY STARTOWE WYPRAWY")
        print(f"  Łazik:            {nazwa}")
        print(f"  Pozycja startowa: ({x}, {y})")
        print(f"  Energia startowa: {energia}")
        print(f"  HP startowe:      {hp}")
        print(f"  Poziom trudności: {trudnosc}")
        print(f"  Limit kroków:     {MAX_KROKOW}")
        print(f"  Granice mapy:     X i Y od -{GRANICA} do +{GRANICA}")
        print()
        print("  WARUNKI KOŃCA: SOS ✓  |  HP=0 ✗  |  Energia=0 ✗  |  Wyjście z mapy ✗  |  Limit kroków ✗")
        linia()
        enter()
        print("\n" * 50)

        # Zbuduj zdarzenia i wybierz cel
        pola, losowe = buduj_zdarzenia(trudnosc)
        pola_opisy   = list(pola.keys())
        pola_wagi    = [v["szansa"] for v in pola.values()]
        losowe_opisy = list(losowe.keys())
        losowe_wagi  = [v["szansa"] for v in losowe.values()]

        CEL_X, CEL_Y = wybierz_cel(x, y)
        enter()

        # Stałe elementy świata (losowane raz na początku)
        ruiny         = {(randint(-10,10), randint(-10,10)) for _ in range(3)}
        stacje        = {(randint(-10,10), randint(-10,10)) for _ in range(3)}
        radiacja      = {(randint(-10,10), randint(-10,10)) for _ in range(3)}

        # PĘTLA GRY
        while True:
            hp_przed      = hp
            energia_przed = energia
            x_przed, y_przed = x, y
            dystans       = abs(CEL_X - x) + abs(CEL_Y - y)

            # Nagłówek kroku
            print("\n" * 50)
            linia("═")
            print(
                f"  KROK: {krok:<4} | "
                f"POS: ({x:>3},{y:>3}) | "
                f"DYSTANS: {dystans:<3} | "
                f"POZOSTAŁO: {MAX_KROKOW - krok} kroków"
            )
            print(
                f"  HP:     {pasek(hp)}\n"
                f"  ENERGIA:{pasek(energia)}"
            )
            linia("─")
            print("  W=góra  A=lewo  S=dół  D=prawo  R=odpoczynek(+10en,-2HP)")
            ruch = input("  Ruch: ").strip().lower()
            print()

            # Ruch
            czy_ruch = True
            if ruch == "w":
                y += 1; energia -= 3; krok += 1
                print("  ↑ Ruch w górę (północ)  [-3 energii]")
            elif ruch == "a":
                x -= 1; energia -= 3; krok += 1
                print("  ← Ruch w lewo (zachód)  [-3 energii]")
            elif ruch == "s":
                y -= 1; energia -= 3; krok += 1
                print("  ↓ Ruch w dół (południe) [-3 energii]")
            elif ruch == "d":
                x += 1; energia -= 3; krok += 1
                print("  → Ruch w prawo (wschód) [-3 energii]")
            elif ruch == "r":
                energia += 10; hp -= 2; czy_ruch = False
                print("  ⏸ ODPOCZYNEK — regeneracja energii (+10 energii, -2 HP)")
            else:
                czy_ruch = False; krok += 1
                print("  ✗ Nieznany klawisz — łazik stoi w miejscu.")

            # Zdarzenie na polu (tylko przy ruchu)
            if czy_ruch:
                wylosowane_pole = choices(pola_opisy, weights=pola_wagi, k=1)[0]
                dane_pola = pola[wylosowane_pole]
            else:
                wylosowane_pole = "Łazik stoi w miejscu."
                dane_pola = {"efekt": {}, "wygrana": False}

            # Zdarzenie losowe (zawsze)
            wylosowane_los = choices(losowe_opisy, weights=losowe_wagi, k=1)[0]
            dane_los = losowe[wylosowane_los]

            print()
            print(f"  [SYTUACJA NA POLU]   {wylosowane_pole}")
            print(f"  [ZDARZENIE LOSOWE] {wylosowane_los}")

            # Zastosuj efekty
            for stat, zm in dane_pola["efekt"].items():
                if stat == "hp":     hp      += zm
                elif stat == "energia": energia += zm
            for stat, zm in dane_los["efekt"].items():
                if stat == "hp":     hp      += zm
                elif stat == "energia": energia += zm

            # Stałe elementy świata
            if (x, y) in ruiny:
                hp -= 5
                print("  ⚠  RUINY: uszkodzenia kadłuba przy przejezdzie! (-5 HP)")
                if "Napotkano ruiny" not in najwazniejsze:
                    najwazniejsze.append("Napotkano ruiny")
            if (x, y) in stacje:
                energia += 15
                print("  ⚡ STACJA ENERGII: doładowanie akumulatorów! (+15 energii)")
                if "Znaleziono stację energii" not in najwazniejsze:
                    najwazniejsze.append("Znaleziono stację energii")
            if (x, y) in radiacja:
                hp -= 10; energia -= 5
                print("  ☢  POLE RADIACYJNE: zakłócenia elektroniki! (-10 HP, -5 energii)")
                if "Wejście w pole radiacyjne" not in najwazniejsze:
                    najwazniejsze.append("Wejście w pole radiacyjne")

            # Mechanika awaryjna
            if energia < 30:
                strata = randint(1, 5)
                hp -= strata
                print(f"  ⚠  SYSTEM AWARYJNY: niskie zasilanie powoduje uszkodzenia! (-{strata} HP)")

            if krok > 0 and krok % 10 == 0:
                energia += 5
                print("  🔄 SYNCHRONIZACJA CO 10 KROKÓW: stabilizacja systemów (+5 energii)")

            # Zapis do dziennika
            dziennik.append(
                f"Krok {krok:>3}: ({x:>3},{y:>3}) | "
                f"HP:{hp:>3} EN:{energia:>3} | "
                f"{wylosowane_pole[:45]}"
            )

            if wylosowane_pole not in ["Łazik stoi w miejscu.", "Pole jest puste i bezpieczne."]:
                if wylosowane_pole not in najwazniejsze:
                    najwazniejsze.append(wylosowane_pole)
            if wylosowane_los != "Systemy wewnętrzne działają stabilnie.":
                if wylosowane_los not in najwazniejsze:
                    najwazniejsze.append(wylosowane_los)

            # Clamp zasobów
            hp      = max(0, min(100, hp))
            energia = max(0, min(100, energia))

            # Podsumowanie kroku
            print()
            print(f"  Pozycja: ({x_przed},{y_przed}) → ({x},{y})")
            delta_hp = hp - hp_przed
            delta_en = energia - energia_przed
            print(f"  HP:      {hp_przed} → {hp}      ({'+' if delta_hp >= 0 else ''}{delta_hp})")
            print(f"  Energia: {energia_przed} → {energia}  ({'+' if delta_en >= 0 else ''}{delta_en})")

            # Warunki końca
            if x == CEL_X and y == CEL_Y:
                print("\n" * 2)
                naglowek("★  GRATULACJE! DOTARŁEŚ DO ŹRÓDŁA SYGNAŁU SOS!  ★")
                jak_zakonczone = "WYGRANA"
                przyczyna      = "Dotarcie do punktu SOS — cel misji osiągnięty!"
                enter()
                break
            elif x < -GRANICA or x > GRANICA or y < -GRANICA or y > GRANICA:
                print("\n" * 2)
                naglowek("✗  PRZEGRANA — ŁAZIK OPUŚCIŁ GRANICE MAPY!", "X")
                jak_zakonczone = "PRZEGRANA"
                przyczyna      = "Łazik wyjechał poza bezpieczną strefę mapy!"
                enter()
                break
            elif hp <= 0:
                print("\n" * 2)
                naglowek("✗  PRZEGRANA — KADŁUB ZNISZCZONY! (HP = 0)", "X")
                jak_zakonczone = "PRZEGRANA"
                przyczyna      = "Integralność kadłuba spadła do zera!"
                enter()
                break
            elif energia <= 0:
                print("\n" * 2)
                naglowek("✗  PRZEGRANA — BRAK ENERGII! (ENERGIA = 0)", "X")
                jak_zakonczone = "PRZEGRANA"
                przyczyna      = "Łazik został unieruchomiony z powodu braku energii!"
                enter()
                break
            elif krok >= MAX_KROKOW:
                print("\n" * 2)
                naglowek(f"✗  PRZEGRANA — PRZEKROCZONO LIMIT {MAX_KROKOW} KROKÓW!", "X")
                jak_zakonczone = "PRZEGRANA"
                przyczyna      = f"Misja trwała zbyt długo (limit: {MAX_KROKOW} kroków)!"
                enter()
                break
            
            print("\n[ENTER → następny krok]")
            input()

        return nazwa, x, y, energia, hp, trudnosc, krok, jak_zakonczone, najwazniejsze, przyczyna, dziennik

    # ==================================================
    def raport(nazwa, sx, sy, s_en, s_hp, s_tr, kx, ky, energia, hp, krok, jak, najwazniejsze, przyczyna, dziennik):
        print("\n" * 50)
        naglowek("■  RAPORT KOŃCOWY Z WYPRAWY  ■", "#")
        print(f"  GRA:              Titan Rover — Expedition")
        print(f"  Nazwa łazika:     {nazwa}")
        print()
        print(" --- PARAMETRY STARTOWE ---------------------------------------------------------")
        print(f"  Pozycja startowa: ({sx}, {sy})")
        print(f"  Energia startowa: {s_en}")
        print(f"  HP startowe:      {s_hp}")
        print(f"  Poziom trudności: {s_tr}")
        print()
        print(" --- WYNIKI ---------------------------------------------------------------------")
        print(f"  Końcowa pozycja:  ({kx}, {ky})")
        print(f"  Wykonane kroki:   {krok} / {MAX_KROKOW}")
        print(f"  Pozostała energia:{energia}   {pasek(energia)}")
        print(f"  Pozostałe HP:     {hp}   {pasek(hp)}")
        print()
        print(" --- NAJWAŻNIEJSZE ZDARZENIA ----------------------------------------------------")
        if najwazniejsze:
            for z in najwazniejsze:
                print(f"    → {z}")
        else:
            print("    → Brak istotnych zdarzeń")
        print()
        print(" --- DZIENNIK WYPRAWY (ostatnie 10 wpisów) --------------------------------------")
        for w in dziennik[-10:]:
            print(f"    {w}")
        print()
        print(" --- ZAKOŃCZENIE ----------------------------------------------------------------")
        print(f"  Przyczyna zakończenia: {przyczyna}")
        wynik = max(0, int(hp * 2 + energia + len(najwazniejsze) * 5 - krok * 0.5))
        print(f"  Status wyprawy:        {jak}")
        print(f"  Wynik punktowy:        {wynik}")
        print(f"  (Formuła: HP×2 + energia + zdarzenia×5 - kroki×0.5, min. 0)")
        linia("#")
        enter("[ ENTER → KONTYNUUJ ]".center(W))

    # ==================================================
    # GŁÓWNA PĘTLA PROGRAMU
    # ==================================================
    instrukcja()
    enter("[ ENTER → rozpocznij konfigurację ]".center(W))

    while True:
        print("\n" * 100)
        nazwa, sx, sy, energia, hp, trudnosc = start_gry()
        s_en, s_hp, s_tr = energia, hp, trudnosc

        krok = 0
        nazwa, kx, ky, energia, hp, trudnosc, krok, jak, najwazniejsze, przyczyna, dziennik = GRA(
            nazwa, sx, sy, energia, hp, trudnosc, krok
        )

        raport(nazwa, sx, sy, s_en, s_hp, s_tr, kx, ky, energia, hp, krok, jak, najwazniejsze, przyczyna, dziennik)

        time.sleep(1)
        os.system("cls" if os.name == "nt" else "clear")

        odp = None
        while odp not in ["t", "n"]:
            odp = input("  Zagrać ponownie? (T / N): ").strip().lower()
        if odp == "n":
            print()
            naglowek("Dziękujemy za grę w Titan Rover — Expedition!")
            print()
            break

except KeyboardInterrupt:
    print("\n\nProgram zatrzymany przez użytkownika (Ctrl+C).")
except Exception as e:
    print(f"\n\nWystąpił nieoczekiwany błąd: {e}")