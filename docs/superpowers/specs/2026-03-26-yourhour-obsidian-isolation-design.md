# Design: Isolamento de Dependências e Redirecionamento - yourhour_obsidian

**Data:** 2026-03-26  
**Status:** Em Revisão  
**Tópico:** Criação de ambiente virtual Python (`venv`) e script de inicialização local para garantir isolamento das dependências do YourHour Sync.

---

## 1. Objetivo
Isolar as dependências do projeto `yourhour_obsidian` em um ambiente virtual local (`.venv`) e garantir que todas as bibliotecas necessárias estejam disponíveis localmente. Criar um `launch_sync.bat` que servirá como ponto de entrada para o Agendador de Tarefas unificado, mantendo a execução autocontida.

## 2. Arquitetura e Ambiente
- **Diretório do Projeto:** `G:\Projetos\yourhour_obsidian`
- **Ambiente de Execução:** Python 3.13 (via `.venv` local).
- **Gerenciamento de Dependências:** `requirements.txt` (atualizado) e `pip`.
- **Fonte de Dados:** Arquivos `.xlsx` / `.xls` do YourHour em `YOURHOUR_DIR`.
- **Destino de Dados:** `VAULT_PATH` configurado no `.env`.

## 3. Componentes e Mudanças

### 3.1. Ambiente Virtual (`.venv`)
- Será criado em `G:\Projetos\yourhour_obsidian\.venv`.
- Dependências a instalar:
    - `openpyxl`
    - `pyyaml`
    - `python-dotenv`
    - `pandas` (faltando no requirements atual)
    - `xlrd` (para ler .xls antigos)

### 3.2. Script de Inicialização (`launch_sync.bat`)
- **Localização:** `G:\Projetos\yourhour_obsidian\launch_sync.bat`
- **Ação:** Executar o script `src/main.py` utilizando o interpretador Python do `.venv` local.
- **Conteúdo Sugerido:**
  ```batch
  @echo off
  "G:\Projetos\yourhour_obsidian\.venv\Scripts\python.exe" "G:\Projetos\yourhour_obsidian\src\main.py" %*
  ```

### 3.3. Configuração (.env)
- Garantir que `VAULT_PATH` e `YOURHOUR_DIR` sejam caminhos absolutos.

## 4. Estratégia de Teste e Validação
1. **Verificação do Venv:** Confirmar que `pandas` e `openpyxl` estão instalados no `.venv`.
2. **Teste de Sincronização:** Executar o `launch_sync.bat` manualmente e verificar se os dados do YourHour são inseridos na nota diária.
3. **Teste de Conversão:** Validar se arquivos `.xls` são convertidos para `.xlsx` corretamente dentro do ambiente isolado.

## 5. Próximos Passos
- Criação do `.venv`.
- Instalação de dependências.
- Criação do `launch_sync.bat`.
- Validação.
