@echo off
echo ========================================
echo YourHour Sync - Agendador de Tarefas
echo ========================================
echo.

echo Criando tarefa agendada...
schtasks /Create /TN "YourHour Sync" /XML "yourhour_sync_task.xml" /F

if %ERRORLEVEL% EQU 0 (
    echo.
    echo Tarefa criada com sucesso!
    echo Execute: schtasks /Run /TN "YourHour Sync"
    echo.
    echo Para ver tarefas: schtasks /Query /TN "YourHour Sync"
    echo Para deletar:   schtasks /Delete /TN "YourHour Sync" /F
) else (
    echo.
    echo Erro ao criar tarefa. Verifique o arquivo XML.
)

pause