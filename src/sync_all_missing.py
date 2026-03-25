import os
import re
import sys
from datetime import date
from collections import defaultdict
import openpyxl
from dotenv import load_dotenv

from handlers.fetch import fetch_daily
from handlers.formatter import format_body, format_frontmatter
from handlers.writer import update_note
from util.paths import daily_note_path, find_latest_yourhour_file
from log import setup_logging


def main():
    load_dotenv()
    logger = setup_logging()
    vault_path = os.environ.get("VAULT_PATH", "/path/to/vault")
    yourhour_dir = os.environ.get("YOURHOUR_DIR", "/path/to/yourhour_data")

    logger.info("Iniciando varredura para atualizar notas faltantes...")

    xlsx_path = find_latest_yourhour_file(yourhour_dir)
    if not xlsx_path:
        logger.error(f"Nenhum arquivo YourHour encontrado em: {yourhour_dir}")
        return

    # Check se é xls ou sem extensão e precisa converter
    base, ext = os.path.splitext(xlsx_path)
    if ext.lower() in (".xls", "") or (not ext and "YourHour" in xlsx_path):
        if not ext:
            # Renomear arquivo sem extensão para .xlsx
            new_name = xlsx_path + ".xlsx"
            try:
                os.rename(xlsx_path, new_name)
                logger.info(f"Arquivo renomeado: {xlsx_path} -> {new_name}")
                xlsx_path = new_name
            except Exception as e:
                logger.warning(
                    f"Não foi possível renomear arquivo: {e}. Tentando converter..."
                )

        if xlsx_path.endswith(".xls"):
            logger.info("Convertendo .xls para .xlsx usando pandas...")
            import pandas as pd

            df = pd.read_excel(xlsx_path)
            new_path = xlsx_path + "x"
            df.to_excel(new_path, index=False, sheet_name="Raw Data")
            xlsx_path = new_path
            logger.info(f"Conversão concluída: {xlsx_path}")

    # Passo 1: Encontrar todas as datas disponíveis na planilha
    logger.info("Lendo planilha para descobrir datas disponíveis...")
    wb = openpyxl.load_workbook(xlsx_path, read_only=True)
    ws = wb["Raw Data"]

    available_dates = set()
    from handlers.fetch import _parse_date
    from datetime import datetime

    for row in ws.iter_rows(min_row=2, values_only=True):
        if not row or len(row) < 2:
            continue
        row_date = row[1]

        current_row_date = None
        if isinstance(row_date, (date, datetime)):
            current_row_date = (
                row_date.date() if hasattr(row_date, "date") else row_date
            )
        elif isinstance(row_date, str):
            current_row_date = _parse_date(row_date)

        if current_row_date:
            available_dates.add(current_row_date)

    wb.close()

    logger.info(f"Encontradas {len(available_dates)} datas na planilha.")

    # Passo 2: Verificar quais notas existem e não têm o bloco yh
    dates_to_update = []

    for target_date in sorted(available_dates):
        note_path = daily_note_path(vault_path, target_date)
        if os.path.isfile(note_path):
            with open(note_path, "r", encoding="utf-8") as f:
                content = f.read()

            # Se não tem a tag do yourhour, marcamos pra atualizar
            if (
                "<!-- yh:start -->" not in content
                and "cel:" not in content.split("---")[1]
                if "---" in content
                else True
            ):
                dates_to_update.append(target_date)

    logger.info(
        f"Encontradas {len(dates_to_update)} notas diárias precisando de atualização."
    )

    # Passo 3: Atualizar
    success_count = 0
    for target_date in dates_to_update:
        note_path = daily_note_path(vault_path, target_date)
        logger.info(f"Aplicando atualização em: {target_date.isoformat()}")

        try:
            # Reutiliza o fetch_daily que já lê a planilha, infelizmente lê de novo o arquivo inteiro,
            # mas como são apenas os faltantes pode ser aceitável. Pra otimizar precisaríamos refatorar fetch_daily.
            usage = fetch_daily(xlsx_path, target_date)
            if not usage.apps:
                logger.warning(f"Sem apps para {target_date}")
                continue

            fm_data = format_frontmatter(usage)
            body_block = format_body(usage)
            update_note(note_path, fm_data, body_block)
            success_count += 1

        except Exception as e:
            logger.error(f"Falha ao atualizar {target_date}: {e}")

    logger.info(f"Finalizado. {success_count} notas atualizadas com sucesso.")


if __name__ == "__main__":
    main()
