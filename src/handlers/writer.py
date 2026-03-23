import logging
import os
import re

from util.yaml_helpers import deep_merge, parse_note, rebuild_note

logger = logging.getLogger("yh-sync.writer")

YH_START = "<!-- yh:start -->"
YH_END = "<!-- yh:end -->"


def update_note(note_path: str, fm_data: dict, body_block: str) -> None:
    """Atualiza nota diária com dados do YourHour.

    - Frontmatter: deep merge da chave 'cel'
    - Corpo: insere/substitui bloco entre yh:start e yh:end em ## Dados
    """
    if not os.path.isfile(note_path):
        raise FileNotFoundError(f"Nota não encontrada: {note_path}")

    with open(note_path, "r", encoding="utf-8") as f:
        content = f.read()

    frontmatter, body = parse_note(content)

    # Merge frontmatter
    frontmatter = deep_merge(frontmatter, fm_data)
    logger.info("Frontmatter atualizado com chave 'cel'")

    # Merge corpo
    body = _merge_body_block(body, body_block)

    result = rebuild_note(frontmatter, body)

    with open(note_path, "w", encoding="utf-8") as f:
        f.write(result)

    logger.info("Nota salva: %s", note_path)


def _merge_body_block(body: str, block: str) -> str:
    """Insere ou substitui bloco yh:start/end na seção ## Dados."""
    pattern = re.compile(
        rf"{re.escape(YH_START)}.*?{re.escape(YH_END)}",
        re.DOTALL,
    )

    if pattern.search(body):
        body = pattern.sub(block, body)
        logger.info("Bloco YH atualizado (merge)")
    else:
        # Inserir após bloco AW se existir, senão no final de ## Dados
        aw_end = body.find("<!-- aw:end -->")
        if aw_end != -1:
            insert_pos = body.index("\n", aw_end) + 1 if "\n" in body[aw_end:] else len(body)
            body = body[:insert_pos] + "\n" + block + "\n" + body[insert_pos:]
        else:
            dados_match = re.search(r"(## Dados\b.*?)(\n## |\n# |\Z)", body, re.DOTALL)
            if dados_match:
                insert_pos = dados_match.end(1)
                body = body[:insert_pos] + "\n" + block + "\n" + body[insert_pos:]
                logger.info("Bloco YH inserido em ## Dados")
            else:
                body = body.rstrip() + "\n\n" + block + "\n"
                logger.warning("Seção ## Dados não encontrada, bloco inserido no final")

    return body
