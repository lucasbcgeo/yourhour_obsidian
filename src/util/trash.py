import os


def trash_reference_files(paths: set[str], logger) -> None:
    """Move source spreadsheets used by the sync to the OS recycle bin."""
    existing_paths = []
    seen = set()

    for path in paths:
        normalized = os.path.abspath(path)
        if normalized in seen or not os.path.isfile(normalized):
            continue
        seen.add(normalized)
        existing_paths.append(normalized)

    if not existing_paths:
        return

    try:
        from send2trash import send2trash
    except ImportError:
        logger.error(
            "send2trash não está instalado; arquivos de referência não foram movidos para a lixeira: %s",
            ", ".join(existing_paths),
        )
        return

    for path in existing_paths:
        try:
            send2trash(path)
            logger.info("Arquivo de referência movido para a lixeira: %s", path)
        except Exception:
            logger.exception("Falha ao mover arquivo de referência para a lixeira: %s", path)
