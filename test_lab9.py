"""Integracja rzeczywistych kontrolek Tk, zapisów i ponownego odczytu."""

import json
from pathlib import Path
import tempfile
import tkinter as tk
import unittest
from unittest.mock import patch
from xml.etree import ElementTree

import pandas as pd
from pandas.testing import assert_frame_equal
from PIL import Image

from data_session import DataError
from export_service import export_csv, export_figure, write_export
from lab9 import StudioApp


BASE = Path(__file__).resolve().parent


class ExportFlowTests(unittest.TestCase):
    def setUp(self):
        self.root = tk.Tk()
        self.root.withdraw()
        self.app = StudioApp(self.root)
        self.temp = tempfile.TemporaryDirectory()
        self.directory = Path(self.temp.name)

    def tearDown(self):
        self.app.close()
        self.temp.cleanup()

    def load(self, name="dane_przecinek.csv"):
        self.app.path.set(str(BASE / name))
        self.app.load_file()
        self.root.update()

    def save(self, kind, name):
        path = self.directory / name
        with patch("lab9.filedialog.asksaveasfilename", return_value=str(path)):
            self.app.save(kind)
        self.assertTrue(path.is_file(), self.app.status.get())
        return path

    def test_full_gui_flow_csv_report_and_three_plot_formats(self):
        self.load()
        c = self.app.controller
        raw = c.session.raw.copy(deep=True)
        c.operate("duplicates")
        c.operate("range", column="housing_median_age", minimum="1", maximum="52", action="missing")
        c.operate("missing", action="impute")
        self.app.refresh()
        self.app.draw_button.invoke()
        self.root.update()
        self.assertIsNotNone(self.app.canvas)
        for separator in [",", ";"]:
            self.app.output_separator.set(separator)
            path = self.save("csv", f"clean-{ord(separator)}.csv")
            assert_frame_equal(pd.read_csv(path, sep=separator), c.session.current.reset_index(drop=True))
        report = json.loads(self.save("report", "report.json").read_text(encoding="utf-8"))
        self.assertEqual(len(report["operations"]), 3)
        self.assertEqual(report["after"]["missing_cells"], 0)
        self.assertEqual(report["before"]["rows"], len(raw))
        for extension in ("png", "pdf", "svg"):
            path = self.save("figure", "plot." + extension)
            if extension == "png":
                with Image.open(path) as img:
                    img.verify()
            elif extension == "svg":
                self.assertTrue(ElementTree.parse(path).getroot().tag.endswith("svg"))
            else:
                self.assertTrue(path.read_bytes().startswith(b"%PDF-"))
                self.assertIn(b"%%EOF", path.read_bytes())
        assert_frame_equal(raw, c.session.raw)

    def test_canvas_replaced_and_invalidated_after_change(self):
        self.load()
        self.app.draw_plot()
        old_widget = self.app.canvas.get_tk_widget()
        self.app.draw_plot()
        self.assertFalse(old_widget.winfo_exists())
        self.assertEqual(len(self.app.plot_holder.winfo_children()), 1)
        self.app.reset_button.invoke()
        self.assertIsNone(self.app.canvas)
        self.assertEqual(str(self.app.figure_button["state"]), "disabled")

    def test_export_buttons_fit_minimum_window(self):
        self.root.deiconify()
        self.root.geometry("960x680")
        self.root.update()
        for button in (self.app.csv_button, self.app.report_button, self.app.figure_button,
                       self.app.status_label):
            self.assertTrue(button.winfo_viewable())
            self.assertGreaterEqual(button.winfo_height(), button.winfo_reqheight())
            self.assertLessEqual(button.winfo_rooty() + button.winfo_height(),
                                 self.root.winfo_rooty() + self.root.winfo_height())

    def test_operation_controls_fit_minimum_window(self):
        self.root.deiconify()
        self.root.geometry("960x680")
        self.app.notebook.select(self.app.clean_tab)
        self.root.update()
        for widget in (self.app.operation_box, self.app.column_box, self.app.action_box,
                       *self.app.range_entries, self.app.apply_button, self.app.reset_button):
            with self.subTest(widget=str(widget)):
                self.assertTrue(widget.winfo_viewable())
                self.assertGreaterEqual(widget.winfo_rootx(), self.app.clean_tab.winfo_rootx())
                self.assertLessEqual(widget.winfo_rootx() + widget.winfo_width(),
                                    self.app.clean_tab.winfo_rootx() + self.app.clean_tab.winfo_width())

    def test_cancel_and_save_error_keep_session_and_plot(self):
        self.load()
        self.app.draw_plot()
        session, canvas = self.app.controller.session, self.app.canvas
        with patch("lab9.filedialog.asksaveasfilename", return_value=""):
            self.app.save("csv")
        with patch("lab9.filedialog.asksaveasfilename", return_value=str(self.directory / "missing" / "out.csv")), \
                patch("lab8.messagebox.showerror") as error:
            self.app.save("csv")
            error.assert_called_once()
        self.assertIs(self.app.controller.session, session)
        self.assertIs(self.app.canvas, canvas)

    def test_source_protection_atomic_failure_and_bad_format(self):
        self.load()
        with self.assertRaises(DataError):
            export_csv(self.app.controller, self.app.controller.path)
        target = self.directory / "keep.csv"
        target.write_text("original", encoding="utf-8")
        def fail(path):
            path.write_text("partial", encoding="utf-8")
            raise OSError("simulated disk error")
        with self.assertRaises(DataError):
            write_export(target, fail)
        self.assertEqual(target.read_text(), "original")
        self.assertEqual(list(self.directory.iterdir()), [target])
        with self.assertRaises(DataError):
            export_figure(None, self.directory / "plot.png")
        self.app.draw_plot()
        with self.assertRaises(DataError):
            export_figure(self.app.canvas.figure, self.directory / "plot.txt")

    def test_semicolon_input_roundtrip(self):
        self.load("dane_srednik.csv")
        path = self.save("csv", "semicolon.csv")
        assert_frame_equal(pd.read_csv(path), self.app.controller.session.current)


if __name__ == "__main__":
    unittest.main()
