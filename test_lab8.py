"""Testy stanu i rzeczywistych kontrolek Tkinter (wymagają pulpitu)."""

from pathlib import Path
import tempfile
import tkinter as tk
import unittest
from unittest.mock import patch

import pandas as pd
from pandas.testing import assert_frame_equal

from data_session import DataError, DataSession
from session_controller import SessionController
from lab8 import StudioApp


BASE = Path(__file__).resolve().parent


class ControllerTests(unittest.TestCase):
    def setUp(self):
        self.controller = SessionController()
        self.controller.load(BASE / "dane_przecinek.csv")

    def test_invalid_load_retains_previous_session(self):
        session = self.controller.session
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "empty.csv"
            path.write_text("", encoding="utf-8")
            with self.assertRaises(DataError):
                self.controller.load(path)
        self.assertIs(self.controller.session, session)

    def test_pipeline_reset_and_audit(self):
        raw = self.controller.session.raw.copy(deep=True)
        self.controller.operate("duplicates")
        self.controller.operate("range", column="housing_median_age", minimum="1", maximum="52", action="missing")
        self.controller.operate("missing", action="impute")
        self.assertEqual(len(self.controller.session.current), 11)
        self.assertEqual(self.controller.session.current.isna().sum().sum(), 0)
        assert_frame_equal(self.controller.session.raw, raw)
        self.controller.operate("reset")
        assert_frame_equal(self.controller.session.current, raw)
        self.assertEqual(len(self.controller.session.audit_log), 4)

    def test_failed_operation_is_atomic(self):
        before = self.controller.session
        for options in [dict(minimum="abc", maximum="52"), dict(minimum="52", maximum="1")]:
            with self.assertRaises(DataError):
                self.controller.operate("range", column="housing_median_age", **options)
            self.assertIs(self.controller.session, before)
        with self.assertRaises(DataError):
            self.controller.operate("iqr", column="median_income", factor="0")
        self.assertIs(self.controller.session, before)

    def test_drop_all_is_rejected(self):
        before = self.controller.session
        with self.assertRaises(DataError):
            self.controller.operate("range", column="housing_median_age", minimum="-2", maximum="-1", action="drop")
        self.assertIs(self.controller.session, before)

    def test_eligible_columns_ignore_constant_empty_infinite_and_bool(self):
        self.controller.session = DataSession(pd.DataFrame({
            "n": [1., 2., 3.], "constant": [1, 1, 1], "empty": [None]*3,
            "infinite": [float("inf")]*3, "category": ["a", "b", "a"], "flag": [True, False, True]}))
        self.assertEqual(self.controller.plot_columns("histogram"), ["n"])
        self.assertEqual(self.controller.plot_columns("bar"), ["category", "flag"])

    def test_reference_numeric_conversion_updates_choices(self):
        self.controller.load(BASE / "california_housing_projekt2.csv")
        self.assertEqual(self.controller.session.current.shape, (20840, 9))
        self.assertEqual(self.controller.session.profile()["duplicate_records"], 200)
        for name in self.controller.columns():
            self.controller.operate("numeric", column=name)
        self.assertIn("MedInc", self.controller.plot_columns("scatter"))
        self.assertIn("MedHouseVal", self.controller.plot_columns("scatter"))


class GuiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            probe = tk.Tk()
            probe.destroy()
        except tk.TclError as exc:
            raise unittest.SkipTest(f"Brak pulpitu Tk: {exc}")

    def setUp(self):
        self.root = tk.Tk()
        self.app = StudioApp(self.root)
        self.errors = []
        self.error_patch = patch("lab8.messagebox.showerror", side_effect=lambda *a, **kw: self.errors.append(a))
        self.error_patch.start()
        self.root.update()

    def tearDown(self):
        self.app.clear_plot()
        self.root.update_idletasks()
        self.root.destroy()
        self.error_patch.stop()

    def load(self, name):
        self.app.path.set(str(BASE / name))
        self.app.load_button.invoke()
        self.root.update()

    def test_initial_controls_and_missing_file_selection(self):
        self.assertTrue(self.app.apply_button.instate(["disabled"]))
        self.assertTrue(self.app.draw_button.instate(["disabled"]))
        self.app.load_button.invoke()
        self.assertEqual(len(self.errors), 1)
        self.assertTrue(self.root.winfo_exists())

    def test_load_preview_profile_and_switch_schema(self):
        self.load("dane_przecinek.csv")
        self.assertEqual(len(self.app.preview.get_children()), 12)
        self.assertIn("missing_pct", self.app.profile_text.get("1.0", "end"))
        self.assertIn("median_income", self.app.x_box["values"])
        self.load("dane_srednik.csv")
        self.assertEqual(len(self.app.preview.get_children()), 6)
        self.assertNotIn("median_income", self.app.x_box["values"])
        self.assertEqual(self.app.controller.session.current.shape, (6, 4))
        self.assertFalse(self.errors)

    def test_bad_file_and_encoding_keep_old_preview(self):
        self.load("dane_przecinek.csv")
        old = self.app.controller.session
        with tempfile.TemporaryDirectory() as directory:
            for text in ["", "a,b\n1,2,3\n"]:
                path = Path(directory) / "bad.csv"
                path.write_text(text, encoding="utf-8")
                self.app.path.set(str(path))
                self.app.load_button.invoke()
                self.assertIs(self.app.controller.session, old)
                self.assertEqual(len(self.app.preview.get_children()), 12)
        self.app.encoding.set("unknown-encoding")
        self.load("dane_przecinek.csv")
        self.assertEqual(len(self.errors), 3)
        self.assertIs(self.app.controller.session, old)
        self.assertTrue(self.root.winfo_exists())

    def test_actions_history_reset_and_invalid_parameters(self):
        self.load("dane_przecinek.csv")
        self.app.apply_button.invoke()
        self.assertEqual(len(self.app.preview.get_children()), 11)
        self.assertIn("drop_exact_duplicates", self.app.history.get("1.0", "end"))
        self.app.operation.set("Zakres wartości")
        self.app.refresh_operations()
        self.app.minimum.set("abc")
        self.app.apply_button.invoke()
        self.assertEqual(len(self.errors), 1)
        self.app.reset_button.invoke()
        self.assertEqual(len(self.app.preview.get_children()), 12)
        self.assertIn("reset", self.app.history.get("1.0", "end"))

    def test_plots_replace_canvas_and_invalidate_on_mutation(self):
        self.load("dane_przecinek.csv")
        for kind in ["Histogram", "Punktowy", "Pudełkowy", "Słupkowy", "Korelacja"]:
            self.app.kind.set(kind)
            self.app.refresh_plots()
            if kind == "Słupkowy":
                self.assertNotIn("median_income", self.app.x_box["values"])
            self.app.draw_button.invoke()
            self.root.update()
            self.assertIsNotNone(self.app.canvas)
            self.assertEqual(len(self.app.plot_holder.winfo_children()), 1)
        self.app.reset_button.invoke()
        self.assertIsNone(self.app.canvas)
        self.assertFalse(self.errors)

    def test_wrong_type_no_selection_and_bins_show_error(self):
        self.load("dane_przecinek.csv")
        for column in ["ocean_proximity", ""]:
            self.app.x.set(column)
            self.app.draw_plot()
            self.assertIsNone(self.app.canvas)
        self.app.refresh_plots()
        self.app.bins.set("0")
        self.app.draw_button.invoke()
        self.assertEqual(len(self.errors), 3)
        self.assertTrue(self.root.winfo_exists())

    def test_cancel_file_dialog_preserves_path(self):
        self.app.path.set("unchanged.csv")
        with patch("lab8.filedialog.askopenfilename", return_value=""):
            self.app.choose_file()
        self.assertEqual(self.app.path.get(), "unchanged.csv")

    def test_reference_csv_preview_and_profile(self):
        self.load("california_housing_projekt2.csv")
        self.assertIn("20840", self.app.summary.get())
        self.assertIn("1080", self.app.summary.get())
        self.assertEqual(len(self.app.preview.get_children()), 100)
        self.assertIn("MedInc", self.app.column_box["values"])
        self.assertFalse(self.errors)


if __name__ == "__main__":
    unittest.main()
