# Lab 8 — weryfikacja i demonstracja

Autor: Szymon Głogowski. Wykonano 22.11.2026 z pomocą OpenAI Codex / ChatGPT.

## Zakres kamienia milowego

Instrukcja projektu, strona 2: Tkinter/ttk, stan sesji, wczytanie, profil
i wybór parametrów. Do pokazania: GUI ładuje CSV, pokazuje profil i pozwala
wybierać poprawne kolumny. Błędny plik nie zamyka aplikacji, kontrolki
odświeżają się po zmianie zbioru, brak ukrytych zmiennych globalnych.
Osadzenie wykresu jest już dostępne dodatkowo; eksport z GUI i końcowe
oddanie należą do lab 9. Ten dokument nie deklaruje ukończenia lab 9.

## Uruchomienie

```powershell
.venv\Scripts\python.exe lab8.py
```

Można od razu wskazać CSV:

```powershell
.venv\Scripts\python.exe lab8.py california_housing_projekt2.csv
```

Przy uruchamianiu z innego folderu podaj pełne ścieżki. Tkinter pochodzi
z instalacji Pythona, nie z pip. Na Windows wybierz instalację Pythona
z Tcl/Tk. Na Linux potrzebne są Tk i sesja graficzna.

## Co pokazać prowadzącej — scenariusz na około 5 minut

1. Uruchom `lab8.py`. Pokaż wybór pliku, separator `auto`, przecinek lub
   średnik oraz kodowanie. Przed wczytaniem operacje są nieaktywne.
2. Wczytaj `dane_przecinek.csv`. Podgląd: 12 rekordów, 10 kolumn,
   2 braki i 1 pełny duplikat. W zakładce „Profil i problemy” pokaż typy,
   statystyki, braki i procenty, unikalność oraz diagnozę IQR.
3. W „Wykres” wybierz Histogram: lista X zawiera zmienne liczbowe,
   nie zawiera `ocean_proximity`. Dla Słupkowego wybierz
   `ocean_proximity`. Przy Punktowym/Korelacji listy X i Y wykluczają
   wybór tej samej kolumny. Stałe i puste zmienne są pomijane.
4. Wczytaj `dane_srednik.csv` (auto lub jawnie średnik). Pokaż 6×4,
   polskie znaki i nowe listy kolumn; stare nazwy z poprzedniego CSV znikają.
5. Spróbuj wczytać pusty plik, nieistniejący plik lub wadliwy CSV.
   Pojawia się komunikat; okno i poprzednio poprawnie wczytana sesja
   pozostają dostępne. Anulowanie wyboru pliku niczego nie zmienia.
6. Wczytaj `california_housing_projekt2.csv`: 20840×9, 1080 braków,
   200 nadmiarowych pełnych duplikatów. To samo wejście co w Downloads;
   porównano SHA-256 obu plików. Nie zakładaj nazw kolumn z małych danych.
7. Dodatkowo: usuń duplikaty, pokaż 20840→20640 i wpis w historii.
   Wybierz „Konwertuj kolumnę na liczby” dla `MedInc`, następnie dla
   `MedHouseVal`. Błędne tokeny stają się brakami; listy wykresów odświeżają
   się. Możesz pokazać wykres punktowy tych kolumn. Konwersja jest jawna,
   nie jest wykonywana automatycznie przy wczytaniu.
8. Pokaż reset: wraca oryginalny zbiór i typy, historia pozostaje.
   Wyjaśnij: `DataSession` przechowuje `raw`, `current` i audyt,
   `SessionController` zarządza stanem oraz doborem kolumn,
   `StudioApp` przechowuje kontrolki. Stan nie jest ukryty w globalach.

Przygotowanie błędnego pliku do punktu 5: utwórz dowolny pusty `.csv`
w edytorze albo wpisz w polu ścieżki nazwę nieistniejącego pliku.
Nie trzeba zmieniać dołączonych danych testowych.

## Wykonane sprawdzenia

Polecenie: `.venv\Scripts\python.exe -m unittest -v`.
Wynik: **62 testy, OK**, bez pominięć, 36,123 s na tym komputerze Windows.
W tym 31 testów lab 6, 17 lab 7 i 14 lab 8 (6 kontrolera, 8 Tkinter).

Testy lab 8 uruchamiają rzeczywiste okna Tk, wywołują przyciski i sprawdzają
stan kontrolek. Okna komunikatów i dialog wyboru są zastępowane w testach,
aby nie wymagać ręcznego zamykania; w samej aplikacji są standardowymi
dialogami Tkinter. Na komputerze bez pulpitu testy GUI są jawnie pomijane.

Sprawdzono: oba separatory, zmianę schematu, pełny profil, pusty i wadliwy
plik, błędne kodowanie, brak wyboru, błędny typ kolumny i przedziały,
reguły zakresu/IQR, ochronę poprzedniej sesji, blokadę usunięcia wszystkich
rekordów, historię/reset, pięć typów wykresów, usuwanie poprzedniego canvas
i unieważnienie wykresu po zmianie danych. Referencyjny CSV sprawdzono
zarówno przez kontroler, jak i przycisk wczytania GUI.

Dodatkowo obejrzano rzeczywiste okno aplikacji z własnymi danymi:
podgląd tabeli, liczniki, panel operacji i dostępność parametrów.
Automatyczne testy lab 7 sprawdziły ponowne otwarcie eksportów PNG/SVG.
W bibliotece Seaborn pojawia się ostrzeżenie o przyszłym wycofaniu
parametru `vert`; nie powoduje niepowodzenia testów.

## Ograniczenia i dalszy etap

- Podgląd pokazuje 100 pierwszych rekordów; obliczenia obejmują cały zbiór.
- Wczytywanie i obliczenia działają w głównym wątku: bardzo duże CSV mogą
  chwilowo zablokować okno. Stan jest przechowywany w pamięci.
- Lista wykresów filtruje typy i zmienność; dopiero budowanie wykresu
  sprawdza kompletne wspólne pary. Niepoprawna para daje komunikat.
- Dla braków pusta kolumna wyboru oznacza wszystkie kolumny, inaczej
  operacja dotyczy jednej wskazanej. Reguły zakresu są konfigurowane
  oddzielnymi operacjami, a ich parametry pozostają w historii.
- Zapis CSV, raportu i wykresu przez dialogi GUI pozostaje na lab 9.
  Istniejące CLI lab 6 i 7 nadal obsługują eksport.
- ZIP jest kopią stanu na lab 8. Końcowe oddanie projektu jest na lab 9,
  według terminu na platformie, i wymaga osobnej weryfikacji końcowej.

## Porządkowanie repozytorium

Z wersji GitHub usunięto pięć powielonych `*_przed_po.svg`; pozostawiono
pięć odpowiadających PNG. Lokalnych SVG nie kasowano, również dlatego,
że miały już zmiany przed rozpoczęciem tej pracy. CLI nadal odtwarza SVG.
Własne `dane_*.csv`, zbiór referencyjny, kod, testy, przykładowe wyniki
i raporty pozostają. Cache, środowisko, pliki robocze i ZIP są ignorowane.
