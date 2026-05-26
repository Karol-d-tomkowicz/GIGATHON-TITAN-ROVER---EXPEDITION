Projekt został wykonany w Python 3.11 jako symulator tekstowy bez użycia bibliotek zewnętrznych.
> Tekstowy symulator wyprawy autonomicznego łazika na Tytanie z systemem losowych zdarzeń, zarządzaniem zasobami oraz dynamicznym światem 2D.

# 🚀 Titan Rover – Expedition

## 📌 Opis projektu
Titan Rover – Expedition to tekstowa symulacja wyprawy łazika w dwuwymiarowym świecie.

Gracz steruje łazikiem w systemie turowym, poruszając się w czterech kierunkach (W / A / S / D). Może również zdecydować się na odpoczynek. Każdy ruch wpływa na stan misji przez losowe zdarzenia oraz system zasobów.

Celem gry jest dotarcie do sygnału SOS zanim skończy się energia, łazik zostanie zniszczony albo użytkownik przekroczy limit kroków (150).

## 🎯 Cel gry
Dotrzeć do sygnału SOS, unikając:
- wyczerpania energii
- zniszczenia łazika (HP = 0)
- przekroczenia limitu kroków (150)
- wyjścia poza mapę

## 🌍 Świat gry
Gra odbywa się na mapie 2D:
- X: od -20 do 20
- Y: od -20 do 20

W trakcie gry pojawiają się losowe zdarzenia wpływające na przebieg wyprawy.

## 🌍 Elementy świata
Na mapie losowane są stałe obiekty:

- ⚠ Ruiny — uszkodzenia kadłuba (-5 HP)
- ⚡ Stacje energii — odzysk energii (+15)
- ☢ Pola radiacyjne — zakłócenia systemów (-10 HP, -5 energii)

## ⚙️ Mechanika
Każda tura obejmuje:

- wybór ruchu (W / A / S / D)
- możliwość odpoczynku (R)
- zmianę pozycji (x, y)
- zużycie energii
- losowanie zdarzenia terenowego
- losowanie zdarzenia systemowego
- aktualizację HP i energii
- sprawdzenie warunków zakończenia gry

Dodatkowo:
- przy energii poniżej 30 uruchamia się system awaryjny
- co 10 kroków następuje synchronizacja systemów (+5 energii)

## 🧪 Zasoby
- ⚡ Energia – zużywa się przy ruchu
- ❤️ HP – stan techniczny łazika

Jeśli któryś spadnie do 0 → koniec gry.

## 🎲 Zdarzenia
W grze mogą wystąpić:
- zdarzenia terenowe
- zdarzenia systemowe
- brak zdarzeń (spokojna tura)

Wpływają na HP i energię.

## 🧭 Warunki końca gry
Gra kończy się gdy:

- dotrzesz do SOS (wygrana)
- HP = 0
- energia = 0
- wyjście poza mapę
- przekroczysz limit 150 kroków

## 📊 Raport końcowy
Po zakończeniu gry:
- nazwa łazika
- startowe parametry
- końcowa pozycja
- liczba kroków
- HP i energia
- ważne zdarzenia
- powód zakończenia
- wynik

## ▶️ Uruchomienie
Wymagania:
Python 3.11

Uruchom:
```bash
python main.py
```

## 🔁 Ponowna gra
Można uruchomić kolejną wyprawę bez restartu programu.

## 🧠 Python 3.11 standard library:
  - random
  - json
  - os
  - time

## 📁 Pliki
- main.py
- config.json
- README.md

## 👨‍💻 Autor
Projekt edukacyjny – symulacja wyprawy łazika w świecie 2D.

## ⭐ Dlaczego ten projekt
- dynamiczny system zdarzeń
- losowość + strategia gracza
- symulacja zasobów (energia / HP)
- wiele możliwych zakończeń