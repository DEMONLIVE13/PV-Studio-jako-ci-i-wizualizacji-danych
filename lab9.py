"""Lab 9: kompletne Studio jakości danych z eksportem wyników."""

import argparse
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, ttk

from data_session import DataError
from export_service import export_csv, export_figure, export_report
from lab8 import StudioApp as BaseStudioApp


class StudioApp(BaseStudioApp):
    def __init__(self, master):
        super().__init__(master)
        master.title("PV Studio | Jakość i wizualizacja danych | Szymon Głogowski")
        master.protocol("WM_DELETE_WINDOW", self.close)

    def _layout(self):
        super()._layout()
        panel = ttk.LabelFrame(self, text="5. Eksport aktualnej sesji", padding=8)
        # Rezerwuj miejsce przed rozciągliwym notebookiem, także w małym oknie.
        panel.pack(side="bottom", fill="x", pady=(6, 0), before=self.notebook)
        ttk.Label(panel, text="Separator CSV:").pack(side="left")
        self.output_separator = tk.StringVar(value=",")
        self.combo(panel, self.output_separator, [",", ";"], width=4).pack(side="left", padx=8)
        self.csv_button = ttk.Button(panel, text="Zapisz CSV…", command=lambda: self.save("csv"))
        self.csv_button.pack(side="left", padx=4)
        self.report_button = ttk.Button(panel, text="Zapisz raport JSON…", command=lambda: self.save("report"))
        self.report_button.pack(side="left", padx=4)
        self.figure_button = ttk.Button(panel, text="Zapisz wykres…", command=lambda: self.save("figure"))
        self.figure_button.pack(side="left", padx=4)

    def refresh(self):
        super().refresh()
        state = "normal" if self.controller.session is not None else "disabled"
        self.csv_button.configure(state=state)
        self.report_button.configure(state=state)

    def clear_plot(self):
        super().clear_plot()
        self.figure_button.configure(state="disabled")

    def draw_plot(self):
        super().draw_plot()
        self.figure_button.configure(state="normal" if self.canvas is not None else "disabled")

    def save(self, kind):
        options = {
            "csv": ("cleaned.csv", [("CSV", "*.csv")]),
            "report": ("raport_sesji.json", [("Raport JSON", "*.json")]),
            "figure": ("wykres.png", [("PNG", "*.png"), ("PDF", "*.pdf"), ("SVG", "*.svg")]),
        }
        name, types = options[kind]
        path = filedialog.asksaveasfilename(parent=self.winfo_toplevel(), title="Zapisz wynik",
                    initialfile=name, defaultextension=Path(name).suffix, filetypes=types)
        if not path:
            self.status.set("Anulowano zapis. Możesz wybrać lokalizację ponownie.")
            return
        try:
            if kind == "csv":
                result = export_csv(self.controller, path, self.output_separator.get())
            elif kind == "report":
                result = export_report(self.controller, path)
            else:
                result = export_figure(self.canvas.figure if self.canvas else None, path,
                                       source=self.controller.path)
        except DataError as exc:
            self.show_error(exc)
            return
        self.status.set(f"Zapisano: {result}")

    def close(self):
        self.clear_plot()
        self.winfo_toplevel().destroy()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", nargs="?", type=Path)
    args = parser.parse_args()
    root = tk.Tk()
    app = StudioApp(root)
    if args.csv:
        app.path.set(str(args.csv))
        root.after(100, app.load_file)
    root.mainloop()


if __name__ == "__main__":
    main()
