# Weryfikacja lab 9

Data: 29.11.2026. Środowisko: Windows, Python 3.12.10, zależności z README.

## Wynik testów

Polecenie: `python -m unittest discover -v` (lokalne biblioteki w `.audit-deps/`).
Wynik: **69 testów OK, bez pominięć**, 48,509 s.
Lab 6: 31; lab 7: 17; lab 8: 14; lab 9: 7 testów.
Najnowszy przegląd dodał poziome przewijanie profilu i poprawił układ operacji
przy minimalnym rozmiarze okna. Test obejmuje również widoczność tych kontrolek.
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

## Kontrola dodatkowa po poprawce układu

Pełna seria 26.11.2026: 68 testów OK, bez pominięć, 23,859 s.
Dodano test widoczności przycisków eksportu i statusu przy 960 × 680.
Poprawiono kolejność układania paneli: notebook nie ucina już eksportu ani statusu.

Przegląd natywnego GUI przez Computer Use: obejrzano podgląd, profil,
operacje i historię oraz histogram w oknie. Po poprawce panel eksportu
oraz komunikat stanu są w całości widoczne. Otworzono systemowy dialog
zapisu wykresu i sprawdzono anulowanie. Zapisy i ponowny odczyt wszystkich
formatów obejmują testy integracyjne; nie deklarujemy ręcznego przejścia
każdej kombinacji parametrów i dialogów.

Ponownie uruchomiono demo_california.py na zbiorze referencyjnym:
20 840 → 20 640 rekordów, 1080 → 0 braków; pięć porównań PNG/SVG.
Przykładowy PDF wcześniej otwarto pypdf i wyrenderowano przez Poppler.
