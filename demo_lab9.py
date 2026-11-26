"""Odtwarzalny zestaw eksportów tej samej usługi, z której korzysta GUI."""

from pathlib import Path

from export_service import export_csv, export_figure, export_report
from session_controller import SessionController
from visualizations import build_figure


def main():
    base = Path(__file__).resolve().parent
    controller = SessionController()
    controller.load(base / "dane_przecinek.csv")
    controller.operate("duplicates")
    controller.operate("range", column="housing_median_age", minimum="1", maximum="52", action="missing")
    controller.operate("missing", action="impute")
    controller.operate("iqr", column="median_income", action="flag")
    export_csv(controller, base / "cleaned.csv")
    export_report(controller, base / "raport_lab9.json")
    for stem, kind, x, y, formats in [
        ("histogram_lab9", "histogram", "median_income", None, ["png", "svg"]),
        ("scatter_lab9", "scatter", "median_income", "median_house_value", ["png", "pdf"]),
    ]:
        figure = build_figure(controller.session.current, kind, x, y)
        try:
            for extension in formats:
                export_figure(figure, base / f"{stem}.{extension}", source=controller.path)
        finally:
            figure.clear()
    print("Eksport lab 9: cleaned.csv, raport_lab9.json i cztery pliki wykresów.")


if __name__ == "__main__":
    main()
