import logging
from collections import defaultdict
from datetime import date, datetime

import openpyxl
import xlrd

from data.models import AppUsage, DailyUsage

logger = logging.getLogger("yh-sync.fetch")

# Formato de data na planilha
_DATE_FORMATS = ["%Y/%m/%d", "%Y-%m-%d"]


def _parse_date(raw: str) -> date | None:
    for fmt in _DATE_FORMATS:
        try:
            return date.fromisoformat(raw) if fmt == "%Y-%m-%d" else date(*map(int, raw.split("/")))
        except (ValueError, TypeError):
            continue
    return None


def _iter_rows(path: str):
    """Itera as linhas de dados da aba 'Raw Data', suportando .xlsx (openpyxl)
    e .xls legado (xlrd). Retorna tuplas de 8 valores por linha."""
    if path.lower().endswith(".xls"):
        wb = xlrd.open_workbook(path)
        ws = wb.sheet_by_name("Raw Data") if "Raw Data" in wb.sheet_names() else wb.sheet_by_index(0)
        for r in range(1, ws.nrows):
            yield [ws.cell_value(r, c) for c in range(min(8, ws.ncols))]
    else:
        wb = openpyxl.load_workbook(path, read_only=True)
        ws = wb["Raw Data"]
        for row in ws.iter_rows(min_row=2, values_only=True):
            yield list(row)[:8]
        wb.close()


def _to_date(value) -> date | None:
    """Converte célula de data (datetime xlrd/openpyxl, string ou serial) para date."""
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    if isinstance(value, float):
        # serial do Excel (dias desde 1899-12-30)
        base = date(1899, 12, 30)
        return base + __import__("datetime").timedelta(days=value)
    if isinstance(value, str):
        return _parse_date(value)
    return None


def fetch_daily(xlsx_path: str, target_date: date, ignore_system: bool = True) -> DailyUsage:
    """Lê a planilha (.xlsx ou .xls legado) e retorna dados de uso do dia."""
    app_seconds: dict[str, float] = defaultdict(float)
    app_launches: dict[str, int] = defaultdict(int)

    for row in _iter_rows(xlsx_path):
        if len(row) < 8:
            continue
        _, row_date, app_name, usage_secs, launch_count, _, is_system, _ = row

        current_row_date = _to_date(row_date)

        if current_row_date != target_date:
            continue

        if ignore_system and is_system == "Yes":
            continue

        if not app_name or not usage_secs:
            continue

        try:
            secs = float(usage_secs)
        except (TypeError, ValueError):
            continue
        app_seconds[app_name] += secs
        app_launches[app_name] += int(float(launch_count or 0))

    apps = [
        AppUsage(name=name, duration_seconds=secs, launch_count=app_launches[name])
        for name, secs in sorted(app_seconds.items(), key=lambda x: -x[1])
    ]

    total = sum(a.duration_seconds for a in apps)
    logger.info("YourHour %s: %d apps, %.0fs total", target_date.isoformat(), len(apps), total)

    return DailyUsage(
        date=target_date.isoformat(),
        total_seconds=total,
        apps=apps,
    )
