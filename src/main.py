import argparse
import os
import sys
from datetime import date

from dotenv import load_dotenv

from handlers.fetch import fetch_daily
from handlers.formatter import format_body, format_frontmatter
from handlers.writer import update_note
from log import setup_logging
from util.paths import daily_note_path, find_latest_yourhour_file
from util.trash import trash_reference_files


def main():
    load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))
    logger = setup_logging()

    parser = argparse.ArgumentParser(description="Sync YourHour → Obsidian daily note")
    parser.add_argument(
        "--date",
        type=date.fromisoformat,
        default=date.today(),
        help="Data alvo no formato YYYY-MM-DD (padrão: hoje)",
    )
    args = parser.parse_args()

    target_date: date = args.date
    vault_path = os.environ.get("VAULT_PATH", "/path/to/vault")
    yourhour_dir = os.environ.get("YOURHOUR_DIR", "/path/to/yourhour_data")

    xlsx_path = find_latest_yourhour_file(yourhour_dir)
    if not xlsx_path:
        logger.error("Nenhum arquivo YourHour encontrado em: %s", yourhour_dir)
        sys.exit(1)
    reference_files = {xlsx_path}

    # Conversão de .xls para .xlsx ou renomear arquivo sem extensão
    base, ext = os.path.splitext(xlsx_path)

    def _is_ole2(path):
        """Verifica se o arquivo é formato OLE2 (.xls antigo) pelos magic bytes."""
        try:
            with open(path, "rb") as f:
                return f.read(4) == b"\xd0\xcf\x11\xe0"
        except OSError:
            return False

    needs_processing = (
        ext.lower() in (".xls", "")
        or (not ext and "YourHour" in xlsx_path)
        or _is_ole2(xlsx_path)
    )

    if needs_processing:
        try:
            import pandas as pd

            if not ext:
                new_path = xlsx_path + ".xlsx"
                if not os.path.exists(new_path) or os.path.getmtime(
                    xlsx_path
                ) > os.path.getmtime(new_path):
                    logger.info("Renomeando arquivo sem extensão para .xlsx...")
                    os.rename(xlsx_path, new_path)
                    logger.info(f"Arquivo renomeado: {new_path}")
                xlsx_path = new_path
                reference_files = {xlsx_path}
            elif xlsx_path.lower().endswith(".xls") or _is_ole2(xlsx_path):
                new_path = base + ".converted.xlsx"
                if not os.path.exists(new_path) or os.path.getmtime(
                    xlsx_path
                ) > os.path.getmtime(new_path):
                    logger.info("Convertendo .xls (OLE2) para .xlsx...")
                    df = pd.read_excel(xlsx_path)
                    df.to_excel(new_path, index=False, sheet_name="Raw Data")
                    logger.info(f"Conversão concluída: {new_path}")
                xlsx_path = new_path
                reference_files.add(xlsx_path)
        except Exception as e:
            logger.warning(
                f"Não foi possível converter/verificar o arquivo: {e}. Tentando ler diretamente."
            )

    note_path = daily_note_path(vault_path, target_date)
    if not os.path.isfile(note_path):
        logger.error("Nota diária não encontrada: %s", note_path)
        sys.exit(1)

    logger.info("Sincronizando %s → %s", target_date.isoformat(), note_path)

    # Fetch
    try:
        usage = fetch_daily(xlsx_path, target_date)
    except Exception:
        logger.exception("Erro ao ler dados do YourHour")
        sys.exit(1)

    if not usage.apps:
        logger.warning("Nenhum dado encontrado para %s", target_date.isoformat())
        sys.exit(0)

    # Format
    fm_data = format_frontmatter(usage)
    body_block = format_body(usage)

    # Write
    try:
        update_note(note_path, fm_data, body_block)
    except Exception:
        logger.exception("Erro ao atualizar nota")
        sys.exit(1)

    logger.info("Sync concluído com sucesso!")
    trash_reference_files(reference_files, logger)


if __name__ == "__main__":
    main()
