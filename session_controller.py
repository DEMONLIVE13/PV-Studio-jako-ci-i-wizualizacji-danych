"""Stan aplikacji i dobór parametrów, bez zależności od Tkinter."""

from copy import deepcopy
from pathlib import Path

import numpy as np
import pandas as pd
from pandas.api.types import is_bool_dtype, is_complex_dtype, is_numeric_dtype

from data_session import DataError, DataSession, RangeRule
from visualizations import KINDS


class SessionController:
    def __init__(self):
        self.session: DataSession | None = None
        self.path: Path | None = None

    def require_session(self) -> DataSession:
        if self.session is None:
            raise DataError("Najpierw wczytaj plik CSV.")
        return self.session

    def load(self, path, **options):
        # Wadliwy nowy plik nie niszczy poprzedniej sesji.
        candidate = DataSession.from_csv(path, **options)
        self.session, self.path = candidate, Path(path).resolve()

    def columns(self, category="all"):
        if self.session is None:
            return []
        frame = self.session.current
        if category == "all":
            return list(frame.columns)
        return [name for name in frame if is_numeric_dtype(frame[name])
                and not is_bool_dtype(frame[name]) and not is_complex_dtype(frame[name])]

    def plot_columns(self, kind):
        if kind not in KINDS:
            raise DataError("Wybierz poprawny rodzaj wykresu.")
        if self.session is None:
            return []
        frame = self.session.current
        if kind != "bar":
            return [name for name in self.columns("numeric")
                    if frame[name].replace([np.inf, -np.inf], np.nan).dropna().nunique() >= 2]
        result = []
        for name in frame:
            values = frame[name]
            valid_type = (is_bool_dtype(values) or isinstance(values.dtype, pd.CategoricalDtype)
                          or (not is_numeric_dtype(values) and
                              all(isinstance(x, str) for x in values.dropna())))
            if valid_type and 1 <= values.nunique() <= 20:
                result.append(name)
        return result

    def operate(self, operation, *, column="", action="report", minimum="", maximum="", factor="1.5"):
        candidate = deepcopy(self.require_session())
        if operation == "duplicates":
            candidate.drop_exact_duplicates()
        elif operation == "numeric":
            candidate.convert_numeric(column)
        elif operation == "missing":
            candidate.handle_missing(action, None if not column else [column])
        elif operation == "range":
            try:
                rule = RangeRule(float(minimum), float(maximum))
            except (TypeError, ValueError) as exc:
                raise DataError(f"Podaj poprawne granice liczbowe zakresu. {exc}") from exc
            candidate.apply_range(column, rule, action)
        elif operation == "iqr":
            try:
                value = float(factor)
            except (TypeError, ValueError) as exc:
                raise DataError("Podaj dodatni liczbowy współczynnik IQR, np. 1.5.") from exc
            candidate.handle_outliers(column, factor=value, action=action)
        elif operation == "reset":
            candidate.reset()
        else:
            raise DataError("Nieznana operacja.")
        if candidate.current.empty:
            raise DataError("Operacja usunęłaby wszystkie rekordy. Zmień regułę lub strategię.")
        self.session = candidate
        return candidate.audit_log[-1]
