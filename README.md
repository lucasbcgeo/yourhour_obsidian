# yourhour-obsidian

Syncs YourHour (Android screen time tracker) data into Obsidian daily notes.

## What it does

Reads the latest `.xlsx` export from YourHour, extracts daily app usage, and writes it to the `<!-- yh:start --><!-- yh:end -->` block and `cel:` frontmatter key of the matching daily note.

## Requirements

- Python 3.10+
- [YourHour](https://github.com/yucef/OpenHealthData) exported to `.xlsx`
- Obsidian vault with daily notes (expected path: `VAULT/Diario/YYYY/MM/YYYY-MM-DD.md`)

## Setup

```bash
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your paths
```

### Environment Variables

```env
VAULT_PATH=/path/to/vault
YOURHOUR_DIR=/path/to/yourhour_data
MIN_MINUTES_APPS=1
```

## Usage

```bash
# Sync today
python src/main.py

# Sync specific date
python src/main.py --date 2026-03-22

# Backfill all missing notes
python src/sync_all_missing.py
```

## Architecture

Layered pattern: `fetch → format → write`

```
src/
├── main.py                # CLI entry point
├── sync_all_missing.py    # Backfill script
├── handlers/
│   ├── fetch.py          # Read YourHour xlsx
│   ├── formatter.py      # Build frontmatter + body block
│   └── writer.py         # Merge into daily note
├── data/
│   └── models.py         # AppUsage, DailyUsage dataclasses
├── util/
│   ├── paths.py          # Daily note path resolution
│   ├── time_fmt.py        # seconds → ISO 8601 / display
│   └── yaml_helpers.py   # Frontmatter parse/merge/rebuild
└── log/
    └── __init__.py       # Logging setup
```

## Output

**Frontmatter** — under `cel:`:
```yaml
cel:
  tempo_total: "PT2H15M"
  apps:
    - WhatsApp: "PT1H30M"
    - Chrome: "PT0H45M"
```

**Body** — inside `<!-- yh:start --><!-- yh:end -->`:
```markdown
### Celular  **Tempo total:** 2h15

> [!multi-column]
>> [!smartphone]+  Apps
>> **Tempo ativo:** 2h15
>> - WhatsApp (1h30)
>> - Chrome (45m)
```

---

## yourhour-obsidian (Português)

Sincroniza dados do YourHour (rastreador de tempo de tela do Android) para notas diárias do Obsidian.

## O que faz

Lê o último export `.xlsx` do YourHour, extrai o uso diário de apps e escreve no bloco `<!-- yh:start --><!-- yh:end -->` e chave `cel:` do frontmatter da nota diária correspondente.

## Requisitos

- Python 3.10+
- YourHour exportado para `.xlsx`
- Vault do Obsidian com notas diárias

## Setup

```bash
pip install -r requirements.txt
cp .env.example .env
# Edite o .env com seus caminhos
```

### Variáveis de Ambiente

```env
VAULT_PATH=/path/to/vault
YOURHOUR_DIR=/path/to/yourhour_data
MIN_MINUTES_APPS=1
```

## Uso

```bash
# Sincronizar hoje
python src/main.py

# Sincronizar data específica
python src/main.py --date 2026-03-22

# Preencher notas faltantes
python src/sync_all_missing.py
```

## Arquitetura

Padrão em camadas: `fetch → format → write`

```
src/
├── main.py                # Ponto de entrada CLI
├── sync_all_missing.py    # Script de backfill
├── handlers/
│   ├── fetch.py          # Lê xlsx do YourHour
│   ├── formatter.py      # Monta frontmatter + bloco body
│   └── writer.py         # Faz merge na nota diária
├── data/
│   └── models.py         # Dataclasses AppUsage, DailyUsage
├── util/
│   ├── paths.py          # Resolução de caminho da nota
│   ├── time_fmt.py       # segundos → ISO 8601 / display
│   └── yaml_helpers.py   # Parse/merge/rebuild do frontmatter
└── log/
    └── __init__.py       # Configuração de logging
```
