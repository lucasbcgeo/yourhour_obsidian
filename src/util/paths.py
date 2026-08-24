import os
from datetime import date


def daily_note_path(vault_path: str, target_date: date) -> str:
    """Resolve caminho da nota diária: 02_Notas/Jornada/YYYY/MM/YYYY-MM-DD.md"""
    return os.path.join(
        vault_path,
        "01_Arquivos",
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
        files = [
            os.path.join(directory, f)
            for f in os.listdir(directory)
            if "YourHour Usage Data Sheet" in f
        ]

    if not files:
        return None

    # Verificar se o arquivo mais recente não tem extensão e renomear para .xlsx
    latest_file = max(files, key=os.path.getmtime)
    base, ext = os.path.splitext(latest_file)
    if not ext:
        new_path = latest_file + ".xlsx"
        try:
            os.rename(latest_file, new_path)
            print(f"Arquivo renomeado: {latest_file} -> {new_path}")
            return new_path
        except Exception as e:
            print(f"Erro ao renomear arquivo: {e}")
            return latest_file

    return latest_file
