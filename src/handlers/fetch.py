import logging
from collections import defaultdict
from datetime import date

import openpyxl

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


def fetch_daily(xlsx_path: str, target_date: date, ignore_system: bool = True) -> DailyUsage:
    """Lê a planilha e retorna dados de uso do dia."""
    from datetime import datetime

    wb = openpyxl.load_workbook(xlsx_path, read_only=True)
    ws = wb["Raw Data"]

    app_seconds: dict[str, float] = defaultdict(float)
    app_launches: dict[str, int] = defaultdict(int)

    for row in ws.iter_rows(min_row=2, values_only=True):
        _, row_date, app_name, usage_secs, launch_count, _, is_system, _ = row

        # Converter row_date para objeto date para comparação segura
        current_row_date = None
        if isinstance(row_date, (date, datetime)):
            current_row_date = row_date.date() if hasattr(row_date, "date") else row_date
        elif isinstance(row_date, str):
            current_row_date = _parse_date(row_date)

        if current_row_date != target_date:
            continue

        if ignore_system and is_system == "Yes":
            continue

        if not app_name or not usage_secs:
            continue

        app_seconds[app_name] += float(usage_secs)
        app_launches[app_name] += int(launch_count or 0)

    wb.close()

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
