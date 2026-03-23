import os
from datetime import date


def daily_note_path(vault_path: str, target_date: date) -> str:
    """Resolve caminho da nota diária: 02_Notas/Jornada/YYYY/MM/YYYY-MM-DD.md"""
    return os.path.join(
        vault_path,
        "02_Notas",
        "Jornada",
        target_date.strftime("%Y"),
        target_date.strftime("%m"),
        f"{target_date.isoformat()}.md",
    )


def find_latest_yourhour_file(directory: str) -> str | None:
    """Encontra o arquivo .xls ou .xlsx mais recente na pasta do YourHour."""
    if not os.path.isdir(directory):
        return None

    files = [
        os.path.join(directory, f)
        for f in os.listdir(directory)
        if f.lower().endswith((".xls", ".xlsx")) or "YourHour Usage Data Sheet" in f
    ]

    if not files:
        # Tenta sem extensão se for o caso do Windows
        files = [
            os.path.join(directory, f)
            for f in os.listdir(directory)
            if "YourHour Usage Data Sheet" in f
        ]

    if not files:
        return None

    # Retorna o arquivo com a data de modificação mais recente
    return max(files, key=os.path.getmtime)
