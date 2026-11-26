# Weryfikacja lab 9

Data: 26.11.2026. Środowisko: Windows, Python 3.12.10, zależności z README.

## Wynik testów

Polecenie: `.venv\Scripts\python.exe -m unittest discover -v`.
Wynik: **67 testów OK, bez pominięć**, 60,129 s.
Lab 6: 31; lab 7: 17; lab 8: 14; lab 9: 5 nowych testów.
Testy GUI tworzą rzeczywiste okna i kontrolki Tkinter. Dialogi wyboru plików
oraz komunikaty błędów mają podstawiane odpowiedzi. Nie jest to ręczne
przeklikanie wszystkich systemowych okien dialogowych.

## Macierz odbioru

| Wymaganie | Realizacja i dowód |
| --- | --- |
| CSV przecinek i średnik | Trzy małe dane; CsvTests lab 6 i ponowny odczyt w lab 9. |
| Braki liczbowe i tekstowe | SessionTests: mediana/dominanta, drop/keep, pusta kolumna; profil przed/po. |
| Pełne duplikaty | Kontrolowana para rekordów; test niezależności pozostałych kolumn. |
| Zakres i IQR | Testy report/missing/clip/drop i report/flag/clip/drop; parametry i liczby zmian w audycie. |
| Stałe i nienumeryczne kolumny | FigureTests i GuiTests blokują niedozwolone kolumny oraz błędne parametry. |
| FigureCanvasTkAgg | Wykres w oknie; test wymiany widgetu i unieważnienia po zmianie danych. |
| Eksport CSV | GUI i export_service; odczyt pandas dla obu separatorów, porównanie całej ramki. |
| PNG i SVG | PNG otwierany Pillow, SVG parsowany ElementTree. |
| PDF | Test nagłówka/końca; przykład otwarty pypdf (1 strona), wyrenderowany Poppler i sprawdzony wizualnie. |
| Anulowanie i błędy zapisu | Zachowanie sesji/canvasu, komunikat, brak częściowego pliku, ochrona źródła. |
| Pakiet | package_project.py: jawny manifest, kompletność, testzip; bez środowiska i materiałów roboczych. |

## Odtworzenie pełnego przepływu

1. Uruchom `lab9.py dane_przecinek.csv` według README.
2. Sprawdź profil: 12 rekordów, jeden nadmiarowy duplikat, dwa braki.
3. Usuń pełne duplikaty. Ustaw zakres housing_median_age 1–52 i akcję
   „Zamień na brak”. Uzupełnij braki medianą/dominantą.
4. Oznacz median_income flagą IQR (k=1,5). Nie usuwaj obserwacji automatycznie.
5. Obejrzyj historię: 11 rekordów, zero braków; dane surowe nadal dostępne.
6. Narysuj histogram median_income i scatter median_income/median_house_value.
7. Zapisz CSV, raport JSON oraz wykres w PNG i PDF/SVG. Otwórz wyniki.
8. Anuluj zapis, sprawdź błędny katalog, wykonaj reset i ponownie narysuj wykres.

`demo_lab9.py` odtwarza te operacje i przykładowe eksporty bez dialogów.
Raport lab 9 zawiera cztery operacje, profil przed/po i rzeczywiste czasy.

## Do obrony

Wyjaśnij rozdział DataSession → SessionController → GUI oraz usługę eksportu.
Pokaż, dlaczego mediana ogranicza wpływ skrajnych wartości, czemu outlier
pozostaje oznaczony, jak dobierane są kolumny i jak działa reset.
Przykładowa drobna zmiana: zmień współczynnik IQR i porównaj liczbę flag.
Oceny i zaliczenia obrony ten raport nie przyznaje.

## Kontrola dodatkowa

Przykładowy PDF otwarto parserem pypdf i wyrenderowano przez Poppler.
Przegląd natywnego okna przez Computer Use został przerwany przez
użytkownika klawiszem Escape; nie deklarujemy ukończonego ręcznego
przeglądu GUI. Automatyczne testy rzeczywistych kontrolek przeszły.
