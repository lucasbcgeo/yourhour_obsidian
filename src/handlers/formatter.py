import logging

from data.models import DailyUsage
from util.time_fmt import seconds_to_display, seconds_to_iso

logger = logging.getLogger("yh-sync.formatter")

TOP_N = 5


def format_frontmatter(usage: DailyUsage) -> dict:
    """Gera dict para merge no frontmatter sob chave 'cel'. Durações em ISO 8601."""
    import os
    min_apps = int(os.environ.get("MIN_MINUTES_APPS", "1")) * 60

    cel = {
        "tempo_total": seconds_to_iso(usage.total_seconds),
    }

    if usage.apps:
        cel["apps"] = [
            {app.name: seconds_to_iso(app.duration_seconds)}
            for app in usage.apps
            if app.duration_seconds >= min_apps
        ]

    return {"cel": cel}


def format_body(usage: DailyUsage) -> str:
    """Gera bloco Markdown com callout para celular — texto corrido."""
    lines = []
    total = seconds_to_display(usage.total_seconds)
    apps = usage.apps[:TOP_N]
    h, rem = divmod(int(round(sum(a.duration_seconds for a in apps))), 3600)
    m = rem // 60
    hhmm = f"{h:02d}h{m:02d}"

    lines.append("<!-- yh:start -->")
    lines.append(f"<center><h3> 📱 Celular - Total: {total} </h3></center>")
    lines.append("")
    lines.append("> [!multi-column]")
    lines.append(f">> [!smartphone]- {hhmm}")
    if apps:
        parts = [f"{a.name} **{seconds_to_display(a.duration_seconds)}**" for a in apps]
        lines.append(f">> {' • '.join(parts)}")

    lines.append("")
    lines.append("---")
    lines.append("<!-- yh:end -->")
    return "\n".join(lines)
