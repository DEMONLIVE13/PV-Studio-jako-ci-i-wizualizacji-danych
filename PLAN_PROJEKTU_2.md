# Projekt 2 — zadania na kolejne tygodnie

Autor: **Szymon Głogowski**.

Źródła: `projekt-2-dane.pdf` z 5.10.2026 oraz
`warunki-programowanie-v.pdf` z 6.10.2026.
PDF-y instrukcji pozostają poza repozytorium. Projekt zachowuje płaską
strukturę istniejących modułów; materiały robocze są pomijane przy pakowaniu.

Repozytorium: https://github.com/DEMONLIVE13/PV-Studio-jako-ci-i-wizualizacji-danych

Plan obejmuje kolejne kamienie milowe z instrukcji projektu.
Daty przy etapach oznaczają plan pracy; termin oddania podaje platforma.

## Lab 6 — Pandas i pipeline (10.11.2026)

**Status: ukończony.**

- [x] CSV z przecinkiem i średnikiem, podgląd, kontrolowane błędy.
- [x] Pełny profil: rozmiar, typy, statystyki, braki i procenty, pełne duplikaty, unikalność.
- [x] Konfigurowalne zakresy poprawnych wartości i reguła IQR.
- [x] Pełne duplikaty, usuwanie braków i imputacja medianą/dominantą.
- [x] Obsługa błędnego tekstu i wartości spoza zakresu; jawny wybór obsługi outlierów.
- [x] Kopia surowa, reset bez restartu, audyt parametrów i liczby zmian.
- [x] `cleaned.csv`, raport przed/po JSON i Markdown.
- [x] Trzy małe dane testowe, 31 zaliczonych testów, README, zależności i deklaracja AI.

## Lab 7 — Matplotlib i Seaborn (17.11.2026)

**Status: ukończony.**

- [x] Dodać zależności Matplotlib i Seaborn w `requirements.txt`.
- [x] Utworzyć funkcje przyjmujące dane/parametry i zwracające `Figure`, bez zależności od GUI.
- [x] Zrealizować histogram, scatter, box plot i bar plot z tytułem i opisami osi.
- [x] Walidować wybór, istnienie i typ kolumn, brak danych oraz kolumnę stałą; nie generować mylących wykresów.
- [x] Dodać analizę korelacji dla danych liczbowych i poprawną interpretację: korelacja nie dowodzi przyczynowości.
- [x] Pokazać wykresy dla danych przed i po czyszczeniu, wyjaśniając wpływ operacji.
- [x] Zapisać minimum dwa przykładowe wykresy w katalogu głównym; testować funkcje z backendem bez okna.
- [x] Zaktualizować README, rzeczywisty dziennik zmian, raport testów i status etapu.

Realizacja: `visualizations.py`, `lab7.py`, `test_lab7.py`, pięć porównań
w PNG/SVG oraz `raport_lab7.md`. Szczegóły w `RAPORT_TESTOW.md`.

**Odbiór:** funkcja tworząca wykres na podstawie parametrów, cztery rodzaje
wykresów, czytelne opisy, walidacja typów i krótki opis wniosków.

## Lab 8 — Tkinter/ttk i sesja (24.11.2026)

**Status: ukończony 22.11.2026.**

- [x] Utworzyć GUI Tkinter/ttk korzystające z istniejącego `DataSession`; logikę sesji zachować poza GUI.
- [x] Dodać wybór CSV, separatora i kodowania; błędny plik ma pokazywać komunikat bez zamykania aplikacji.
- [x] Wyświetlać podgląd, profil danych, problemy i listę operacji.
- [x] Dodać wybór kolumn, strategii braków, zakresów, akcji IQR oraz reset danych surowych.
- [x] Udostępnić cztery rodzaje wykresów z listami poprawnych kolumn dopasowanymi do typu wykresu.
- [x] Po zmianie zbioru odświeżać listy i stan kontrolek; unikać ukrytych zmiennych globalnych.
- [x] Sprawdzić scenariusz pustego pliku, złego typu, braku wyboru i złych parametrów reguły.
- [x] Udokumentować rzeczywiste testy GUI, instrukcję uruchomienia i ograniczenia środowiska.
- [x] Zaktualizować README, CHANGELOG, raport testów i status etapu.

**Odbiór:** GUI wczytuje CSV, pokazuje profil i pozwala wybierać poprawne
kolumny; błędny plik nie zamyka programu.

## Lab 9 — integracja, eksport i pakiet końcowy (1.12.2026)

**Status: implementacja ukończona 26.11.2026; pakiet przygotowany do oddania.**

- [x] Osadzić `Figure` przez `FigureCanvasTkAgg`; przy nowym wykresie poprawnie usuwać poprzedni canvas.
- [x] Dokończyć pełny przepływ: wczytanie → diagnoza → wybrane czyszczenie → wykres → eksport.
- [x] Dodać wybór ścieżki zapisu oczyszczonego CSV i wykresu w PNG oraz co najmniej PDF albo SVG.
- [x] Obsłużyć błędy zapisu i anulowanie okien; komunikaty mają wskazywać rozwiązanie problemu.
- [x] Przejść minimalną macierz: oba separatory, braki liczbowe/tekstowe, duplikaty, zakresy, kolumna stała/nienumeryczna, eksport.
- [x] Przetestować ponowny odczyt CSV oraz otwarcie PNG i PDF/SVG; udokumentować test GUI.
- [x] Zachować w katalogu głównym `cleaned.csv`, przykładowy raport i minimum dwa wyeksportowane wykresy.
- [x] Uzupełnić README: instalacja, uruchomienie, funkcje, ograniczenia, autor, źródła, biblioteki i faktyczny zakres AI.
- [x] Uzupełnić raport testów i prawdziwą historię pracy; sprawdzić uruchomienie według README.
- [x] Przygotować instrukcję pakowania `Glogowski_Szymon_P2.zip` bez środowiska wirtualnego, sekretów i zbędnych artefaktów.
- [x] Zaktualizować status etapu i podsumować wynik wraz z linkiem do zmian w GitHub.

**Odbiór:** pełna aplikacja, powtarzalne wyniki, eksporty, dokumentacja,
testy i materiały do krótkiej obrony. Repozytorium nie zastępuje oddania
ZIP na platformie; dokładny termin pochodzi z kursu.

## Kryteria wspólne z PDF-ów

| Obszar | Punkty |
| --- | ---: |
| Wczytywanie i profil | 15 |
| Czyszczenie i ślad zmian | 25 |
| Wizualizacje i interpretacja | 15 |
| GUI i eksport | 15 |
| Architektura i jakość kodu | 10 |
| Walidacja i obsługa błędów | 8 |
| Testy | 5 |
| Dokumentacja, proces i obrona | 7 |
| Razem | 100 |

Nie usuwać outlierów bez pokazania reguły i liczby zmian. Operacje mają
być konfigurowalne, a dane surowe zachowane. Samodzielna obrona i co
najmniej 50/100 pkt są warunkami zaliczenia projektu. Nie deklarować
nieprzeprowadzonych testów, gotowości niewykonanych funkcji ani fikcyjnej
historii pracy. Użycie Codex/ChatGPT ujawniać zgodnie z faktycznym zakresem.
