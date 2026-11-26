"""Eksport aktualnej sesji; zapis tymczasowy chroni istniejący wynik."""

from dataclasses import asdict
import json
import os
from pathlib import Path
import tempfile

from data_session import DataError, DataSession
from lab6 import json_safe


def write_export(path, writer, *, source=None):
    target = Path(path).resolve()
    if source is not None and target == Path(source).resolve():
        raise DataError("Nie nadpisuj pliku źródłowego. Wybierz inną nazwę.")
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(dir=target.parent, suffix=target.suffix, delete=False) as stream:
            temporary = Path(stream.name)
        writer(temporary)
        os.replace(temporary, target)
    except (OSError, ValueError, RuntimeError) as exc:
        raise DataError(f"Nie zapisano {target.name}. Wybierz istniejący katalog z prawem zapisu "
                        f"i zamknij plik w innych programach. Szczegóły: {exc}") from exc
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
    return target


def export_csv(controller, path, separator=","):
    session = controller.require_session()
    if separator not in (",", ";"):
        raise DataError("Wybierz separator przecinek lub średnik.")
    return write_export(path, lambda p: session.current.to_csv(p, index=False, sep=separator,
                        encoding="utf-8-sig"), source=controller.path)


def export_figure(figure, path, *, source=None):
    if figure is None:
        raise DataError("Najpierw utwórz wykres przyciskiem Pokaż wykres.")
    extension = Path(path).suffix.lower().lstrip(".")
    if extension not in ("png", "pdf", "svg"):
        raise DataError("Wybierz rozszerzenie .png, .pdf lub .svg.")
    return write_export(path, lambda p: figure.savefig(p, format=extension, dpi=160,
                        bbox_inches="tight"), source=source)


def export_report(controller, path):
    session = controller.require_session()
    report = json_safe({"source": controller.path.name, "before": DataSession(session.raw).profile(),
                        "after": session.profile(), "operations": [asdict(e) for e in session.audit_log]})
    return write_export(path, lambda p: p.write_text(json.dumps(report, ensure_ascii=False,
                        indent=2, allow_nan=False), encoding="utf-8"), source=controller.path)
