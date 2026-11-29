"""Lab 8: GUI Tkinter/ttk, profil i kontrolowany stan sesji."""

from __future__ import annotations

import argparse
from dataclasses import asdict
import json
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from tkinter.scrolledtext import ScrolledText

import pandas as pd
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from data_session import DataError
from session_controller import SessionController
from visualizations import build_figure, pearson_correlation


PLOTS = {"Histogram": "histogram", "Punktowy": "scatter", "Pudełkowy": "box",
         "Słupkowy": "bar", "Korelacja": "correlation"}
OPERATIONS = {"Usuń pełne duplikaty": "duplicates", "Konwertuj kolumnę na liczby": "numeric",
              "Braki danych": "missing", "Zakres wartości": "range", "Wartości odstające IQR": "iqr"}
ACTIONS = {
    "missing": {"Uzupełnij medianą / dominantą": "impute", "Usuń wiersze z brakami": "drop", "Pozostaw": "keep"},
    "range": {"Tylko raportuj": "report", "Zamień na brak": "missing", "Przytnij": "clip", "Usuń wiersze": "drop"},
    "iqr": {"Tylko raportuj": "report", "Dodaj flagę": "flag", "Przytnij": "clip", "Usuń wiersze": "drop"},
}


class StudioApp(ttk.Frame):
    def __init__(self, master):
        super().__init__(master, padding=12)
        self.controller = SessionController()
        self.canvas = None
        self.pack(fill="both", expand=True)
        master.title("Studio jakości danych — Lab 8 — Szymon Głogowski")
        master.geometry("1180x800")
        master.minsize(960, 680)
        self.path = tk.StringVar()
        self.separator = tk.StringVar(value="auto")
        self.encoding = tk.StringVar(value="utf-8-sig")
        self.decimal = tk.StringVar(value=".")
        self.status = tk.StringVar(value="Wybierz plik CSV, a następnie kliknij Wczytaj.")
        self.summary = tk.StringVar(value="Brak danych")
        self.operation = tk.StringVar(value=next(iter(OPERATIONS)))
        self.column = tk.StringVar()
        self.action = tk.StringVar()
        self.minimum = tk.StringVar(value="1")
        self.maximum = tk.StringVar(value="52")
        self.factor = tk.StringVar(value="1.5")
        self.kind = tk.StringVar(value="Histogram")
        self.x = tk.StringVar()
        self.y = tk.StringVar()
        self.bins = tk.StringVar(value="10")
        self.title = tk.StringVar()
        self._layout()
        self.refresh()

    @staticmethod
    def combo(parent, variable, values=(), width=22):
        return ttk.Combobox(parent, textvariable=variable, values=list(values), state="readonly", width=width)

    def _layout(self):
        ttk.Label(self, text="Studio jakości i wizualizacji danych", font=("Segoe UI", 17, "bold")).pack(anchor="w")
        files = ttk.LabelFrame(self, text="1. Wczytanie CSV", padding=8)
        files.pack(fill="x", pady=8)
        ttk.Entry(files, textvariable=self.path).grid(row=0, column=0, columnspan=7, sticky="ew", padx=(0, 8))
        ttk.Button(files, text="Wybierz plik…", command=self.choose_file).grid(row=0, column=7)
        self.load_button = ttk.Button(files, text="Wczytaj", command=self.load_file)
        self.load_button.grid(row=0, column=8, padx=6)
        files.columnconfigure(0, weight=1)
        for col, (label, var, values) in enumerate([
            ("Separator", self.separator, ["auto", ",", ";"]),
            ("Kodowanie", self.encoding, ["utf-8-sig", "utf-8", "cp1250", "iso-8859-2", "utf-16"]),
            ("Znak dziesiętny", self.decimal, [".", ","]),
        ]):
            ttk.Label(files, text=label).grid(row=1, column=col * 2, sticky="w", pady=(8, 0))
            self.combo(files, var, values, width=14).grid(row=1, column=col * 2 + 1, padx=8, pady=(8, 0))
        ttk.Label(self, textvariable=self.summary, font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(0, 6))
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True)
        self.preview_tab = ttk.Frame(self.notebook, padding=8)
        self.profile_tab = ttk.Frame(self.notebook, padding=8)
        self.clean_tab = ttk.Frame(self.notebook, padding=8)
        self.plot_tab = ttk.Frame(self.notebook, padding=8)
        for tab, label in [(self.preview_tab, "Podgląd"), (self.profile_tab, "Profil i problemy"),
                           (self.clean_tab, "Operacje i historia"), (self.plot_tab, "Wykres")]:
            self.notebook.add(tab, text=label)
        ttk.Label(self.preview_tab, text="Pierwsze 100 rekordów aktualnej wersji; pełny zbiór pozostaje w sesji.").pack(anchor="w")
        self.preview = self._table(self.preview_tab)
        self.profile_text = ScrolledText(self.profile_tab, wrap="none", font=("Consolas", 10))
        profile_scroll = ttk.Scrollbar(self.profile_tab, orient="horizontal", command=self.profile_text.xview)
        profile_scroll.pack(side="bottom", fill="x")
        self.profile_text.configure(xscrollcommand=profile_scroll.set)
        self.profile_text.pack(fill="both", expand=True)
        self._operations_layout()
        self._plot_layout()
        self.status_label = ttk.Label(self, textvariable=self.status, wraplength=1100)
        self.status_label.pack(side="bottom", fill="x", pady=(8, 0), before=self.notebook)

    @staticmethod
    def _table(parent):
        holder = ttk.Frame(parent)
        holder.pack(fill="both", expand=True)
        tree = ttk.Treeview(holder, show="headings")
        vertical = ttk.Scrollbar(holder, orient="vertical", command=tree.yview)
        horizontal = ttk.Scrollbar(holder, orient="horizontal", command=tree.xview)
        tree.configure(yscrollcommand=vertical.set, xscrollcommand=horizontal.set)
        tree.grid(row=0, column=0, sticky="nsew")
        vertical.grid(row=0, column=1, sticky="ns")
        horizontal.grid(row=1, column=0, sticky="ew")
        holder.rowconfigure(0, weight=1)
        holder.columnconfigure(0, weight=1)
        return tree

    def _operations_layout(self):
        panel = ttk.Frame(self.clean_tab)
        panel.pack(fill="x")
        ttk.Label(panel, text="Operacja").grid(row=0, column=0, sticky="w")
        self.operation_box = self.combo(panel, self.operation, OPERATIONS, width=24)
        self.operation_box.grid(row=1, column=0, padx=(0, 8), sticky="ew")
        self.operation_box.bind("<<ComboboxSelected>>", lambda e: self.refresh_operations())
        ttk.Label(panel, text="Kolumna (pusta = wszystkie dla braków)").grid(row=0, column=1, sticky="w")
        self.column_box = self.combo(panel, self.column, width=24)
        self.column_box.grid(row=1, column=1, padx=(0, 8), sticky="ew")
        ttk.Label(panel, text="Strategia / akcja").grid(row=0, column=2, sticky="w")
        self.action_box = self.combo(panel, self.action, width=24)
        self.action_box.grid(row=1, column=2, sticky="ew")
        for column in range(3):
            panel.columnconfigure(column, weight=1, uniform="operations")
        parameters = ttk.Frame(self.clean_tab)
        parameters.pack(fill="x", pady=10)
        self.range_entries = []
        for i, (label, var) in enumerate([("Minimum", self.minimum), ("Maksimum", self.maximum), ("Współczynnik IQR", self.factor)]):
            ttk.Label(parameters, text=label).grid(row=0, column=2*i, padx=(0, 6))
            entry = ttk.Entry(parameters, textvariable=var, width=10)
            entry.grid(row=0, column=2*i+1, padx=(0, 16))
            self.range_entries.append(entry)
        self.apply_button = ttk.Button(parameters, text="Zastosuj operację", command=self.apply_operation)
        self.apply_button.grid(row=1, column=0, columnspan=3, sticky="w", pady=(10, 0))
        self.reset_button = ttk.Button(parameters, text="Przywróć dane surowe", command=self.reset)
        self.reset_button.grid(row=1, column=3, columnspan=3, sticky="w", pady=(10, 0))
        ttk.Label(self.clean_tab, text="Każda operacja jest jawna. IQR: Q1 − k·IQR oraz Q3 + k·IQR. Outlier nie musi być błędem.").pack(anchor="w", pady=6)
        self.history = ScrolledText(self.clean_tab, wrap="word", font=("Consolas", 10))
        self.history.pack(fill="both", expand=True)

    def _plot_layout(self):
        controls = ttk.Frame(self.plot_tab)
        controls.pack(fill="x")
        for col, label in enumerate(["Rodzaj", "Kolumna X", "Kolumna Y", "Przedziały (1–200)"]):
            ttk.Label(controls, text=label).grid(row=0, column=col, sticky="w")
        self.kind_box = self.combo(controls, self.kind, PLOTS, width=16)
        self.kind_box.grid(row=1, column=0, padx=(0, 8))
        self.kind_box.bind("<<ComboboxSelected>>", lambda e: self.refresh_plots())
        self.x_box = self.combo(controls, self.x)
        self.x_box.grid(row=1, column=1, padx=(0, 8))
        self.x_box.bind("<<ComboboxSelected>>", lambda e: self.refresh_plots())
        self.y_box = self.combo(controls, self.y)
        self.y_box.grid(row=1, column=2, padx=(0, 8))
        self.bins_entry = ttk.Entry(controls, textvariable=self.bins, width=12)
        self.bins_entry.grid(row=1, column=3)
        self.draw_button = ttk.Button(controls, text="Pokaż wykres", command=self.draw_plot)
        self.draw_button.grid(row=1, column=4, padx=10)
        ttk.Label(controls, text="Tytuł (opcjonalny)").grid(row=2, column=0, sticky="w", pady=8)
        ttk.Entry(controls, textvariable=self.title).grid(row=2, column=1, columnspan=3, sticky="ew")
        self.plot_note = tk.StringVar(value="")
        ttk.Label(self.plot_tab, textvariable=self.plot_note, wraplength=1000).pack(anchor="w", pady=6)
        self.plot_holder = ttk.Frame(self.plot_tab)
        self.plot_holder.pack(fill="both", expand=True)

    def show_error(self, error):
        self.status.set(f"Błąd: {error}")
        messagebox.showerror("Nie można wykonać działania", str(error), parent=self.winfo_toplevel())

    def choose_file(self):
        path = filedialog.askopenfilename(parent=self.winfo_toplevel(), title="Wybierz dane CSV",
                                          filetypes=[("Pliki CSV", "*.csv"), ("Wszystkie pliki", "*.*")])
        if path:
            self.path.set(path)

    def load_file(self):
        if not self.path.get().strip():
            self.show_error(DataError("Wybierz plik CSV przyciskiem Wybierz plik."))
            return
        try:
            self.controller.load(self.path.get(), separator=None if self.separator.get() == "auto" else self.separator.get(),
                                 encoding=self.encoding.get(), decimal=self.decimal.get())
        except (DataError, OSError, ValueError) as exc:
            self.show_error(exc)
            return
        self.refresh()
        self.status.set(f"Wczytano {self.controller.path.name}. Dane surowe zachowano w osobnej kopii.")

    @staticmethod
    def _text(widget, content):
        widget.configure(state="normal")
        widget.delete("1.0", "end")
        widget.insert("1.0", content)
        widget.configure(state="disabled")

    @staticmethod
    def _choices(box, variable, values, enabled=True):
        box.configure(values=values, state="readonly" if enabled and values else "disabled")
        if variable.get() not in values:
            variable.set(values[0] if values else "")

    def refresh_operations(self):
        loaded = self.controller.session is not None
        operation = OPERATIONS[self.operation.get()]
        values = self.controller.columns("numeric" if operation in ("range", "iqr") else "all")
        if operation == "missing" and loaded:
            values = [""] + values
        self._choices(self.column_box, self.column, values, loaded and operation != "duplicates")
        actions = ACTIONS.get(operation, {})
        self._choices(self.action_box, self.action, list(actions), loaded)
        for i, entry in enumerate(self.range_entries):
            entry.configure(state="normal" if loaded and (operation == "range" if i < 2 else operation == "iqr") else "disabled")
        enabled = loaded and (operation in ("duplicates", "missing") or bool(values))
        self.apply_button.configure(state="normal" if enabled else "disabled")
        self.reset_button.configure(state="normal" if loaded else "disabled")

    def refresh_plots(self):
        kind = PLOTS[self.kind.get()]
        columns = self.controller.plot_columns(kind)
        self._choices(self.x_box, self.x, columns)
        pair = kind in ("scatter", "correlation")
        ys = [name for name in columns if name != self.x.get()] if pair else []
        self._choices(self.y_box, self.y, ys, pair)
        valid = bool(columns) and (not pair or bool(ys))
        self.draw_button.configure(state="normal" if valid else "disabled")
        self.bins_entry.configure(state="normal" if kind == "histogram" and columns else "disabled")
        self.plot_note.set("Listy pomijają kolumny stałe, puste i niezgodne z typem wykresu. "
                           "Dla par sprawdzane są też wspólne obserwacje. Korelacja nie dowodzi przyczynowości."
                           if valid else "Brak odpowiednich kolumn. Wczytaj dane, zmień rodzaj wykresu lub jawnie skonwertuj tekst na liczby.")

    def clear_plot(self):
        if self.canvas is not None:
            self.canvas.get_tk_widget().destroy()
            self.canvas.figure.clear()
            self.canvas = None

    def refresh(self):
        self.clear_plot()
        session = self.controller.session
        self.preview.delete(*self.preview.get_children())
        if session is not None:
            frame = session.current
            profile = session.profile()
            self.summary.set(f"{self.controller.path.name} | Aktualne: {len(frame)} rekordów × {len(frame.columns)} kolumn | "
                             f"Surowe: {len(session.raw)} | Braki: {profile['missing_cells']} | Pełne duplikaty: {profile['duplicate_records']}")
            names = list(frame.columns)
            self.preview.configure(columns=names)
            for name in names:
                self.preview.heading(name, text=name)
                self.preview.column(name, width=145, stretch=False)
            for row in frame.head(100).itertuples(index=False, name=None):
                self.preview.insert("", "end", values=["<brak>" if pd.isna(v) else str(v) for v in row])
            text = "PROFIL KOLUMN (aktualne dane)\n\n" + pd.DataFrame(profile["column_profile"]).T.to_string()
            text += "\n\nSTATYSTYKI OPISOWE\n\n" + frame.describe(include="all").to_string()
            text += "\n\nPROBLEMY: IQR i wartości nieskończone (bez zmiany danych)\n\n"
            text += json.dumps(session.quality_report({}), ensure_ascii=False, indent=2, default=str)
            self._text(self.profile_text, text)
            log = []
            for i, entry in enumerate(session.audit_log, 1):
                log.append(f"{i}. {entry.operation} | {entry.timestamp_utc}\n"
                           f"Rekordy {entry.rows_before} → {entry.rows_after}; dotknięte: {entry.affected_records}; "
                           f"zmienione komórki: {entry.changed_cells}\n"
                           f"{json.dumps(asdict(entry)['parameters'], ensure_ascii=False, default=str)}\n")
            self._text(self.history, "\n".join(log) or "Nie wykonano jeszcze żadnej operacji.")
        else:
            self._text(self.profile_text, "Wczytaj CSV, aby zobaczyć profil i problemy.")
            self._text(self.history, "Brak sesji.")
        self.refresh_operations()
        self.refresh_plots()

    def apply_operation(self):
        try:
            operation = OPERATIONS[self.operation.get()]
            entry = self.controller.operate(operation, column=self.column.get(),
                action=ACTIONS.get(operation, {}).get(self.action.get(), "report"),
                minimum=self.minimum.get(), maximum=self.maximum.get(), factor=self.factor.get())
        except (DataError, ValueError) as exc:
            self.show_error(exc)
            return
        self.refresh()
        self.status.set(f"Wykonano {entry.operation}: {entry.rows_before} → {entry.rows_after} rekordów, "
                        f"zmieniono {entry.changed_cells} komórek. Szczegóły są w historii.")

    def reset(self):
        try:
            self.controller.operate("reset")
        except DataError as exc:
            self.show_error(exc)
            return
        self.refresh()
        self.status.set("Przywrócono dane surowe. Historia operacji została zachowana.")

    def draw_plot(self):
        try:
            session = self.controller.require_session()
            kind = PLOTS[self.kind.get()]
            bins = int(self.bins.get()) if kind == "histogram" else 10
            figure = build_figure(session.current, kind, self.x.get(), self.y.get() or None,
                                  bins=bins, title=self.title.get().strip() or None)
            note = "Wykres aktualnych danych. Dane źródłowe pozostają niezmienione."
            if kind == "correlation":
                result = pearson_correlation(session.current, self.x.get(), self.y.get())
                note = f"Pearson r={result.coefficient:.6f}, pary={result.pairs}. Korelacja nie dowodzi przyczynowości."
        except (DataError, ValueError) as exc:
            self.show_error(exc)
            return
        self.clear_plot()
        self.canvas = FigureCanvasTkAgg(figure, master=self.plot_holder)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(fill="both", expand=True)
        self.plot_note.set(note)
        self.status.set("Utworzono wykres. Po zmianie danych narysuj go ponownie.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", nargs="?", type=Path, help="Opcjonalny CSV do wczytania po starcie")
    args = parser.parse_args()
    root = tk.Tk()
    app = StudioApp(root)
    if args.csv:
        app.path.set(str(args.csv))
        root.after(100, app.load_file)
    root.mainloop()


if __name__ == "__main__":
    main()
