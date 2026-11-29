# Raport testów

## Aktualny przegląd — 29.11.2026

**69 testów OK, bez pominięć, 48,509 s**, Windows / Python 3.12.10.
Uruchomiono `python -m unittest discover -v` z bibliotekami zadeklarowanymi
w `requirements.txt`, zainstalowanymi do lokalnego katalogu `.audit-deps/`.
Katalog zależności i logi robocze nie wchodzą do pakietu ZIP.

Sprawdzono wymagania obu dostarczonych instrukcji PDF, pliki repozytorium
GitHub oraz archiwum z pulpitu (43 pliki, poprawne CRC). Kod źródłowy lokalnej
wersji przed poprawkami odpowiadał wersji GitHub; różnica `cleaned.csv`
dotyczyła zakończeń wierszy, a `.gitignore` zawierał lokalne wykluczenia.

Poprawki: poziome przewijanie szerokiego profilu, elastyczne szerokości
list operacji i osobny wiersz przycisków. Dodano test widoczności wszystkich
kontrolek panelu operacji przy minimalnym rozmiarze okna 960 × 680.
Oględziny działającego okna potwierdziły czytelność panelu i eksportu;
przejrzano też histogram i korelację przed/po. Dokumentacja opisuje funkcje,
reguły, źródła i zakres pomocy AI. W kodzie nie znaleziono brakującej
funkcji obowiązkowej. Ocena procesu pracy i obrona należą do prowadzącej.

Testy obejmują odczyt obu separatorów, profil, błędne dane, strategie
czyszczenia, reset, pięć wizualizacji, obsługę GUI, anulowanie, błąd zapisu
i ponowny odczyt eksportów. Ostrzeżenie Seaborn o przyszłym wycofaniu
parametru `vert` nie wpływa na działanie ani wyniki.

Demonstracja `demo_california.py` również zakończyła się poprawnie:
20 840 → 20 640 rekordów, 1080 → 0 brakujących komórek; wygenerowano
raporty i pięć porównań przed/po w PNG/SVG. Nowy pakiet do oddania
zawiera 43 pliki; kontrola CRC i zgodności każdego pliku z folderem przeszła.

## Ponowna kontrola 26.11.2026 — po przeglądzie GUI

68 testów OK, bez pominięć, 23,859 s. Poprawiono ucinanie panelu eksportu
oraz paska stanu. Nowy test sprawdza widoczność przy minimalnym rozmiarze
960 × 680. Przegląd okna potwierdził czytelność zakładek i histogramu;
sprawdzono dialog eksportu i anulowanie. Demo pełnego zbioru również OK.
Szczegóły: WERYFIKACJA_LAB9.md. Poniżej historyczne wyniki poprzednich uruchomień.

# Weryfikacja końcowa — 26.11.2026

Pełna seria: `.venv\Scripts\python.exe -m unittest discover -v`.
**67 testów OK, zero pominięć**, 60,129 s, Windows / Python 3.12.10.
Lab 6: 31 testów; lab 7: 17; lab 8: 14; lab 9: 5.
Szczegóły aktualnego odbioru: [WERYFIKACJA_LAB9.md](WERYFIKACJA_LAB9.md).

Nowe testy: pełny przepływ GUI z odczytem CSV i raportu; trzy formaty
wykresów; wymiana canvasu; anulowanie i kontrolowany błąd; ochrona wejścia,
atomowy błąd zapisu i nieobsługiwany format; wejście ze średnikiem.
Dialogi są podstawiane, kontrolki i przetwarzanie działają rzeczywiście.

Pierwsza próba systemowym Pythonem nie przeszła z powodu brakujących
Matplotlib, Seaborn i Pillow. Poprawna seria używa projektowego `.venv`
z kompletem zależności. Ostrzeżenie Seaborn o przyszłej zmianie parametru
`vert` w Matplotlib nie wpływa na wynik testów.

Poniżej zachowano historyczne raporty wcześniejszych etapów.

---

# Raport testów — lab 6 i lab 7

Data weryfikacji: **17.11.2026**.

## Środowisko i wynik

Windows, Python 3.12.10, Pandas 2.3.3, Matplotlib 3.10.9,
Seaborn 0.13.2, NumPy 2.5.5. Wykresy testowano z backendem Agg,
bez uruchamiania okien. `pip check`: brak niezgodnych zależności.

```powershell
.venv\Scripts\python.exe -m unittest -v
```

**48 testów zakończonych powodzeniem: 31 dla lab 6 i 17 dla lab 7.**
Końcowy wynik uruchomienia: `Ran 48 tests` / `OK`.
Seaborn 0.13.2 emituje w testach box plotu `PendingDeprecationWarning`
dotyczący parametru `vert`; nie wpływa on na wynik testów ani eksport.

## Sprawdzone przypadki

| Przypadek | Weryfikacja i rezultat |
| --- | --- |
| CSV z przecinkiem i średnikiem | Poprawna liczba kolumn, cytowane pola, polskie znaki, inny schemat danych |
| Niepoprawny CSV i kodowanie | Czytelne błędy, brak cichego pomijania wadliwych wierszy |
| Profil i czyszczenie | Zgodne liczby braków, duplikatów, zakresów i IQR; zachowane niepowiązane kolumny |
| Kopia surowa i reset | Odtworzone rekordy, wartości i kolumny; wejście pozostaje zachowane |
| Histogram | Suma liczebności równa liczbie skończonych obserwacji; wspólne przedziały przed/po |
| Scatter | Punkty zgodne z ręcznie określonymi parami; braki i inf pomijane parami |
| Box plot | Zachowane widoczne wartości odstające oraz oczekiwana mediana |
| Bar plot | Dokładne liczebności kategorii, wspólna kolejność i zera dla brakującej kategorii |
| Pearson | Ręcznie znane r=1 i r=−1, poprawna liczba par i wykluczeń |
| Walidacja | Blokada pustych, stałych i nienumerycznych kolumn, braku wyboru, powtórzonych nazw, złych parametrów i zbyt małej liczby par |
| Stan funkcji | Wyniki są obiektami Figure; brak zmian wejściowego DataFrame, globalnego rozmiaru fontu i listy okien pyplot |
| Eksport PNG/SVG | Ponowne otwarcie PNG przez Pillow oraz parsowanie SVG; sprawdzono wszystkie 10 eksportów CLI |
| Ochrona wyników | Błąd walidacji nie nadpisuje poprzednich eksportów; wejście nie może być ścieżką wyniku |
| Powtarzalność CSV | Takie same parametry dają taki sam oczyszczony CSV; raport audytu ma rzeczywisty czas uruchomienia |

## Scenariusz demonstracyjny

Uruchomiono polecenia instalacji zależności i pracy z README:

```powershell
.venv\Scripts\python.exe lab6.py dane_przecinek.csv --range housing_median_age 1 52 --range-action missing --missing impute --outlier median_income --outlier-action flag
.venv\Scripts\python.exe lab7.py dane_przecinek.csv cleaned.csv
```

Wynik czyszczenia: **12→11 rekordów**, **2→0 brakujących komórek**,
usunięty jeden nadmiarowy pełny duplikat. Wiek 120 zastąpiono przez brak
i medianę 37,5. Uzupełniono też brak `total_bedrooms` medianą 375
i `ocean_proximity` dominantą `NEAR BAY`. Dochód 90 pozostał w danych,
a `median_income__outlier` wskazuje jeden rekord.

Wynik lab 7: pięć porównań w PNG i SVG oraz `raport_lab7.md`.
Pearson dochód/wartość domu: **0,660885** dla 12 par przed
i **0,668561** dla 11 par po. Wnioski wskazują ograniczenia małej próby
i nie utożsamiają korelacji z przyczynowością.

Wszystkie pięć PNG obejrzano: tytuły, osie, liczebności i oba panele
są czytelne. Wspólna skala zachowuje widoczność wieku 120 przed
czyszczeniem i dochodu 90 w obu wersjach. SVG sprawdzono przez parser XML.

## Zakres sprawdzenia repozytorium

Porównano lokalny folder i wejściowe archiwum ze stanem GitHuba
`32b63670ba6b720ff10b2f97bd08a5e7eaa1748e` z 10.11.2026.
Kod i dane lab 6 były zgodne po uwzględnieniu LF/CRLF.
Lokalny raport JSON różnił się wyłącznie czasami operacji.
Na tym etapie brakowało funkcji, testów i eksportów lab 7; dodano je
w bieżącej aktualizacji. README zawiera autora imieniem i nazwiskiem,
rzeczywiste zależności, funkcje, ograniczenia i deklarację pomocy AI.

## Pozostały zakres

- Dane są syntetyczne. Nie sprawdzono pliku referencyjnego prowadzącej,
  ponieważ nie został udostępniony.
- Testy GUI i osadzenia wykresu należą do lab 8–9 i nie były jeszcze wykonywane.
- Kontrola otwarcia plików obejmuje PNG i SVG. Eksport PDF jest dostępny
  jako opcja; nie jest częścią tej weryfikacji.


## 22.11.2026 — lab 8

Pełna seria `python -m unittest -v`: **62 testy OK**, 36,123 s, bez pominięć.
Dodano 14 testów kontrolera i rzeczywistych kontrolek Tkinter.
Zakres, scenariusze, ograniczenia i sprawdzenie wizualne:
[WERYFIKACJA_LAB8.md](WERYFIKACJA_LAB8.md).
