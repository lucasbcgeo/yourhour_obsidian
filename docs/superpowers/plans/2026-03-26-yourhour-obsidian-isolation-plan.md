# yourhour-obsidian Isolation Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Isolate the `yourhour_obsidian` project dependencies into a local Python `venv` and create a local `launch_sync.bat` to act as the stable entry point for the external unified scheduler.

**Architecture:** Create a local `.venv` for Python 3.13, install dependencies (including pandas for Excel conversion), and create a `.bat` wrapper. This wrapper will be called by the existing external `.ps1` coordinator.

**Tech Stack:** Python 3.13, `venv`, `pandas`, `openpyxl`, `pyyaml`, `python-dotenv`.

---

### Task 1: Environment Setup

**Files:**
- Create: `G:\Projetos\yourhour_obsidian\.venv`
- Modify: `G:\Projetos\yourhour_obsidian\requirements.txt`

- [ ] **Step 1: Update requirements.txt**

```text
openpyxl
pyyaml
python-dotenv
pandas
xlrd
```

- [ ] **Step 2: Create the virtual environment**

Run: `python -m venv G:\Projetos\yourhour_obsidian\.venv`
Expected: Folder `.venv` created in the project root.

- [ ] **Step 3: Install dependencies in the venv**

Run: `G:\Projetos\yourhour_obsidian\.venv\Scripts\pip install -r G:\Projetos\yourhour_obsidian\requirements.txt`
Expected: Libraries installed.

- [ ] **Step 4: Verify installation**

Run: `G:\Projetos\yourhour_obsidian\.venv\Scripts\pip list`
Expected: List includes `pandas`.

---

### Task 2: Create local launch_sync.bat

**Files:**
- Create: `G:\Projetos\yourhour_obsidian\launch_sync.bat`

- [ ] **Step 1: Write the batch file**

```batch
@echo off
"G:\Projetos\yourhour_obsidian\.venv\Scripts\python.exe" "G:\Projetos\yourhour_obsidian\src\main.py" %*
```

- [ ] **Step 2: Test the batch file manually**

Run: `G:\Projetos\yourhour_obsidian\launch_sync.bat --help`
Expected: Help message for `main.py`.

---

### Task 3: Configuration Check

**Files:**
- Modify: `G:\Projetos\yourhour_obsidian\.env`

- [ ] **Step 1: Verify Absolute Paths**

- Ensure `VAULT_PATH` and `YOURHOUR_DIR` are absolute.

- [ ] **Step 2: Final test**

Run: `G:\Projetos\yourhour_obsidian\launch_sync.bat`
Expected: "Sync concluído com sucesso!" or similar in logs.
