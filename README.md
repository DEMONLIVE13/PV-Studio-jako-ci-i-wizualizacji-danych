# PV Studio

### Studio jakości i wizualizacji danych

**Programowanie V · Projekt 2 · Laboratoria 6–9**  
Autor: **Szymon Głogowski**

Wczytaj CSV, sprawdź problemy, wybierz reguły czyszczenia i wyeksportuj wynik.
Każda operacja zostawia ślad: parametry, czas, liczbę rekordów i zmienionych
komórek. Dane surowe pozostają dostępne do resetu.

**Stan:** implementacja lab 6–9 ukończona. **69 testów zaliczonych** na
Windows / Python 3.12.10, 29.11.2026. Oddanie na platformie i obrona
pozostają po stronie autora.

![Rozkład przed i po czyszczeniu](histogram_przed_po.png)

## Szybki start

Wymagania: Python 3.10+ z Tcl/Tk i pulpit graficzny. Sprawdzone środowisko:
Python 3.12.10, pandas 2.3.3, NumPy 2.5.5, Matplotlib 3.10.9,
Seaborn 0.13.2, Pillow 13.0.0. Tkinter jest częścią instalacji Pythona.

Windows PowerShell, w katalogu projektu:

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe lab9.py dane_przecinek.csv
```

Na Linux/macOS użyj `.venv/bin/python`; Linux może wymagać systemowego
pakietu `python3-tk`. Testy GUI potrzebują działającego pulpitu.

## Od danych do wyniku

1. **Wczytanie CSV:** wybierz plik, separator (auto, przecinek lub średnik),
   kodowanie i znak dziesiętny. Wadliwy plik zachowuje poprzednią sesję.
2. **Podgląd i profil:** pierwsze 100 rekordów oraz statystyki pełnego zbioru,
   typy, braki i procenty, unikalność, duplikaty oraz diagnoza IQR.
3. **Operacje i historia:** wybierz kolumnę i strategię. Dostępne są pełne
   duplikaty, jawna konwersja na liczby, braki, zakresy i outliery.
   Reset przywraca dane surowe, zachowując historię.
4. **Wykres:** histogram, punktowy, pudełkowy, słupkowy lub korelacja.
   Listy podpowiadają kolumny odpowiedniego typu. Ustaw tytuł i kliknij
   **Pokaż wykres**. Kolejny wykres zastępuje poprzedni w oknie.
5. **Eksport:** wybierz separator i **Zapisz CSV…**, **Zapisz raport JSON…**
   albo **Zapisz wykres…**. W dialogu wybierz PNG, PDF lub SVG;
   rozszerzenie nazwy określa format. Po zmianie danych narysuj wykres ponownie.

CSV zawiera aktualne dane bez indeksu, w UTF-8 BOM. Raport JSON zawiera
profil przed/po i historię operacji. Anulowanie nie zmienia sesji. Eksport
chroni plik źródłowy; plik tymczasowy i atomowa podmiana chronią istniejący
wynik przed częściowym zapisem. Nadpisanie potwierdza dialog systemowy.

## Reguły analizy

| Operacja | Działanie |
| --- | --- |
| Duplikaty | Usuwa tylko pełne powtórzenia rekordów. |
| Konwersja | Błędny tekst i nieskończoności zamienia na braki po jawnym wyborze kolumny. |
| Braki | Pozostawienie, usunięcie wierszy albo mediana liczb / dominanta tekstu. Całkowicie pusta kolumna pozostaje pusta i jest raportowana. |
| Zakres | Domknięte minimum–maksimum: raport, zamiana na brak, przycięcie lub usunięcie. |
| IQR | Q1 − k·IQR i Q3 + k·IQR; domyślnie k=1,5. Raport, flaga, przycięcie albo usunięcie. Zerowe IQR nie daje aktywnej reguły. |

Outlier może być poprawną obserwacją. Przykład oznacza wysoki dochód flagą
i pozostawia go w danych. Zakres wieku 1–52 dotyczy scenariusza California
Housing; dla innych CSV użytkownik dobiera własne granice. Korelacja
Pearsona **nie dowodzi przyczynowości**. Scatter korzysta z kompletnych,
skończonych par; słupki przedstawiają liczebności kategorii.

## Dane i odtwarzanie wyników

| Plik | Oczekiwany wynik |
| --- | --- |
| `dane_przecinek.csv` | 12 × 10; jeden duplikat, dwa braki, wiek 120 i wysoki dochód. Po demo: 11 rekordów, zero braków, mediana wieku 37,5, flaga IQR. |
| `dane_srednik.csv` | 6 × 4; polskie znaki, braki liczbowe/tekstowe, duplikat i wiek 200. |
| `dane_brzegowe.csv` | 5 × 4; błędny token, inf, stała i pusta kolumna; błędne wykresy są blokowane. |
| `california_housing_projekt2.csv` | Zmodyfikowany zbiór referencyjny dostarczony do projektu. Jawnej konwersji wymagają m.in. MedInc i MedHouseVal. |

Trzy małe pliki są syntetyczne. Aplikacja nie pobiera danych z sieci.

```powershell
# Eksporty lab 9 przez tę samą usługę co GUI:
.venv\Scripts\python.exe demo_lab9.py
# Czyszczenie i raport CLI lab 6:
.venv\Scripts\python.exe lab6.py dane_przecinek.csv --range housing_median_age 1 52 --range-action missing --missing impute --outlier median_income --outlier-action flag
# Pięć porównań przed/po w PNG i SVG:
.venv\Scripts\python.exe lab7.py dane_przecinek.csv cleaned.csv
# Pełna demonstracja zbioru referencyjnego:
.venv\Scripts\python.exe demo_california.py
```

`demo_lab9.py` odtwarza `cleaned.csv`, `raport_lab9.json`, histogram PNG/SVG
i scatter PNG/PDF. Reguły i dane są powtarzalne; czasy operacji zmieniają się
przy uruchomieniu. Wyniki zbioru referencyjnego trafiają do `wyniki_california/`.
[Raport lab 7](raport_lab7.md) opisuje wpływ operacji na porównania przed/po.

![Wykres punktowy po czyszczeniu](scatter_lab9.png)

## Testy i kompletność

```powershell
.venv\Scripts\python.exe -m unittest discover -v
```

69 testów obejmuje logikę, CLI, rzeczywiste kontrolki Tkinter i eksport:
oba separatory, braki, duplikaty, zakresy, IQR, błędne typy, stałe kolumny,
reset, wymianę canvasu, anulowanie i błędy zapisu oraz odczyt wyników.
Dialogi w testach GUI mają podstawiane odpowiedzi.

Profil danych można przewijać także poziomo. Panel operacji dopasowuje
szerokość list do okna, a przyciski znajdują się pod parametrami;
widoczność kontrolek przy 960 × 680 jest sprawdzana automatycznie.

- [Weryfikacja lab 9 i macierz wymagań](WERYFIKACJA_LAB9.md)
- [Raport testów](RAPORT_TESTOW.md)
- [Historia zmian](CHANGELOG.md)
- [Plan laboratoriów](PLAN_PROJEKTU_2.md)

## Struktura

| Pliki | Rola |
| --- | --- |
| `data_session.py` | Dane surowe/aktualne, profil, reguły i dziennik. |
| `session_controller.py` | Stan sesji i operacje niezależne od GUI. |
| `visualizations.py` | Walidacja i funkcje zwracające Figure. |
| `lab8.py`, `lab9.py` | Bazowe GUI i końcowa aplikacja z eksportem. |
| `export_service.py` | Zapis CSV, raportu i wykresów. |
| `lab6.py`, `lab7.py` | Narzędzia CLI wcześniejszych etapów. |
| `test_lab6.py` … `test_lab9.py` | Testy automatyczne. |
| `demo_lab9.py`, `demo_california.py` | Odtwarzanie wyników. |
| `package_project.py` | Pakowanie według jawnej listy wymaganych plików. |

## Pakiet do oddania

```powershell
.venv\Scripts\python.exe package_project.py
```

Powstaje `Glogowski_Szymon_P2.zip` w katalogu projektu. Skrypt sprawdza
kompletność i integralność. Pomija `.venv`, `.git`, cache, sekrety,
PDF-y instrukcji i materiały robocze. ZIP należy przesłać na platformę
w terminie podanym w kursie; GitHub jest uzupełnieniem oddania.
Scenariusz obrony znajduje się w weryfikacji lab 9.

## Ograniczenia

Dane są przetwarzane w pamięci i głównym wątku GUI; duży plik może chwilowo
zablokować okno. Podgląd pokazuje 100 rekordów, analiza cały zbiór.
CSV wymaga unikalnych, niepustych nagłówków i stałej liczby pól.
Folder docelowy musi istnieć. Eksport CSV zapisuje wartości, bez metadanych
typów pandas. Słupki obsługują maksymalnie 20 kategorii. Reguły i obsługa
outlierów wymagają jawnego wyboru użytkownika.

## Źródła i pomoc AI

Wymagania: „Projekt 2. Studio jakości i wizualizacji danych” (5.10.2026)
oraz „Warunki prowadzenia przedmiotu i zasady zaliczenia” (6.10.2026).
Wzorzec osobnych danych surowych/aktualnych i funkcji zwracającej Figure
pochodzi z instrukcji. PDF-y nie są publikowane w repozytorium.

Biblioteki: [pandas](https://pandas.pydata.org/docs/) i
[NumPy](https://numpy.org/doc/) (BSD-3-Clause),
[Matplotlib](https://matplotlib.org/stable/users/index.html) (licencja Matplotlib),
[Seaborn](https://seaborn.pydata.org/tutorial.html) (BSD-3-Clause),
[Pillow](https://pillow.readthedocs.io/) (HPND) i biblioteka standardowa
[Python](https://docs.python.org/3/), w tym Tkinter/ttk i unittest.

**OpenAI Codex / ChatGPT:** pomoc w implementacji lab 6–9, danych
syntetycznych, testów i dokumentacji, analizie wymagań, uruchamianiu
i weryfikacji. Dla lab 9: eksport, testy integracyjne, demonstracja,
pakowanie i uporządkowanie README oraz GitHub. Autor powinien samodzielnie
uruchomić projekt, zrozumieć kod i przygotować się do jego wyjaśnienia
oraz drobnej modyfikacji podczas obrony.
