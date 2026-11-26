"""Zbuduj i sprawdź pakiet do oddania, korzystając z jawnej listy plików."""

from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED


BASE = Path(__file__).resolve().parent
MANIFEST = """
.gitattributes .gitignore README.md requirements.txt CHANGELOG.md
PLAN_PROJEKTU_2.md RAPORT_TESTOW.md WERYFIKACJA_LAB7.md WERYFIKACJA_LAB8.md WERYFIKACJA_LAB9.md
data_session.py session_controller.py visualizations.py export_service.py
lab6.py lab7.py lab8.py lab9.py demo_california.py demo_lab9.py package_project.py
test_lab6.py test_lab7.py test_lab8.py test_lab9.py
dane_przecinek.csv dane_srednik.csv dane_brzegowe.csv california_housing_projekt2.csv
cleaned.csv raport_lab6.json raport_lab6.md raport_lab7.md raport_lab9.json
histogram_przed_po.png scatter_przed_po.png boxplot_przed_po.png barplot_przed_po.png korelacja_przed_po.png
histogram_lab9.png histogram_lab9.svg scatter_lab9.png scatter_lab9.pdf
""".split()


def main():
    missing = [name for name in MANIFEST if not (BASE / name).is_file()]
    if missing:
        raise SystemExit("Brak wymaganych plików: " + ", ".join(missing))
    target = BASE / "Glogowski_Szymon_P2.zip"
    with ZipFile(target, "w", ZIP_DEFLATED) as archive:
        for name in sorted(MANIFEST):
            archive.write(BASE / name, arcname=name)
    with ZipFile(target) as archive:
        assert archive.testzip() is None, "Uszkodzone archiwum"
        assert set(archive.namelist()) == set(MANIFEST), "Niepełne archiwum"
    print(f"Gotowe: {target} ({len(MANIFEST)} plików; {target.stat().st_size:,} bajtów)")


if __name__ == "__main__":
    main()
