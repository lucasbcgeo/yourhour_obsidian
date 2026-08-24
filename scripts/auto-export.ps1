# ============================================================
# YourHour auto-export — PC puxa o XLS do celular via ADB Wi-Fi
#
# SEGURANÇA: só executa se o PC estiver na rede doméstica
# (subnet 192.168.0.x). Nunca rodar em rede pública.
#
# Fluxo:
#   1. Valida rede doméstica
#   2. Conecta ADB ao celular 192.168.0.247:5555
#   3. Acorda tela, abre YourHour, navega e exporta o XLS
#   4. Puxa "YourHour Usage Data Sheet.xls" para G:\Inbox
#
# Uso: powershell -File auto-export.ps1 [-Force]
# ============================================================

param([switch]$Force)

$ErrorActionPreference = "Continue"
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$ADB = "C:\Users\Avell\AppData\Local\Android\Sdk\platform-tools\adb.exe"
$SERIAL = "192.168.0.247:5555"
$DEST_DIR = "G:\Inbox"
$REMOTE_XLS = "/storage/emulated/0/Download/YourHour Usage Data Sheet.xls"
$LOG = "G:\Projetos\yourhour_obsidian\logs\auto-export.log"

function Log($msg) {
    $ts = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    "$ts | $msg" | Out-File -Append -Encoding utf8 $LOG
    Write-Host "[$ts] $msg"
}

Log "=== inicio ==="

# ---- 1. Validacao de rede domestica ----
if (-not $Force) {
    $gw = (Get-NetRoute -DestinationPrefix "0.0.0.0/0" |
        Sort-Object RouteMetric | Select-Object -First 1).NextHop
    Log "Gateway atual: $gw"
    if ($gw -notlike "192.168.0.*") {
        Log "ABORTADO: rede nao-domestica detectada (gateway '$gw'). Use -Force para uso manual."
        exit 1
    }
} else {
    Log "-Force: validacao de rede pulada"
}

# ---- 2. Conectar ADB Wi-Fi ----
& $ADB connect $SERIAL | Out-Null
Start-Sleep -Seconds 2
$state = & $ADB devices | Select-String $SERIAL
if ($state -notmatch "device") {
    Log "ERRO: celular nao conectado via ADB ($SERIAL)"
    exit 1
}
Log "ADB conectado: $SERIAL"

function Tap($x, $y) {
    & $ADB -s $SERIAL shell input tap $x $y
    Start-Sleep -Milliseconds 800
}
function Swipe($x1, $y1, $x2, $y2) {
    & $ADB -s $SERIAL shell input swipe $x1 $y1 $x2 $y2 400
    Start-Sleep -Seconds 1
}
function ScreenText {
    # remove dump anterior pra nao ler conteudo defasado
    & $ADB -s $SERIAL shell rm -f /sdcard/ui.xml | Out-Null
    & $ADB -s $SERIAL shell uiautomator dump /sdcard/ui.xml | Out-Null
    Start-Sleep -Milliseconds 600
    return ((& $ADB -s $SERIAL shell cat /sdcard/ui.xml) -join "")
}
function ScreenHas($text) {
    return (ScreenText).Contains($text)
}

# ---- 3. Acordar e limpar estado ----
& $ADB -s $SERIAL shell input keyevent KEYCODE_WAKEUP
Start-Sleep -Seconds 1
& $ADB -s $SERIAL shell cmd statusbar collapse
& $ADB -s $SERIAL shell svc power stayon true
# ---- 4. Abrir YourHour via monkey (metodo mais estavel) ----
& $ADB -s $SERIAL shell input keyevent KEYCODE_HOME
Start-Sleep -Seconds 1
& $ADB -s $SERIAL shell monkey -p com.mindefy.phoneaddiction.mobilepe -c android.intent.category.LAUNCHER 1 | Out-Null
Start-Sleep -Seconds 4
if (-not (ScreenHas "TEMPO DE USO")) {
    # segunda tentativa apos mais espera
    Start-Sleep -Seconds 3
    & $ADB -s $SERIAL shell monkey -p com.mindefy.phoneaddiction.mobilepe -c android.intent.category.LAUNCHER 1 | Out-Null
    Start-Sleep -Seconds 4
    if (-not (ScreenHas "TEMPO DE USO")) {
        Log "ERRO: dashboard do YourHour nao carregou"
        exit 1
    }
}
Log "Dashboard OK"

# ---- 5. Settings (engrenagem topo direito) ----
Tap 657 126
Start-Sleep -Seconds 2
if (-not (ScreenHas "Configurações gerais")) {
    Log "ERRO: tela Configurações nao abriu"
    exit 1
}
Log "Configuracoes OK"

# ---- 6. Rolar ate 'Exportar dados para XLS' e clicar ----
$found = $false
for ($i = 0; $i -lt 6; $i++) {
    if (ScreenHas "Exportar dados para XLS") { $found = $true; break }
    Swipe 360 1200 360 400
}
if (-not $found) {
    Log "ERRO: 'Exportar dados para XLS' nao encontrado apos scroll"
    exit 1
}
Log "'Exportar dados para XLS' visivel"

# localizar bounds dinamicamente e clicar no centro
$xml = ScreenText
$m = [regex]::Match($xml, 'text="Exportar dados para XLS"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"')
if ($m.Success) {
    Tap ([int](($m.Groups[1].Value + $m.Groups[3].Value) / 2)) ([int](($m.Groups[2].Value + $m.Groups[4].Value) / 2))
} else {
    Tap 208 520   # fallback mapeado manualmente
}
Start-Sleep -Seconds 2

# Select Directory
if (-not (ScreenHas "Select Directory")) {
    Start-Sleep -Seconds 2
}
Tap 360 1350
Start-Sleep -Seconds 3

# rolar ate SALVAR aparecer e clicar
$saved = $false
for ($i = 0; $i -lt 8; $i++) {
    if ((ScreenText).Contains("SALVAR")) {
        Tap 610 1400
        $saved = $true
        break
    }
    Swipe 360 1300 360 600
}
Start-Sleep -Seconds 5
if (-not $saved) { Log "AVISO: botao SALVAR nao localizado explicitamente" }

# ---- 7. Puxar o XLS ----
$dest = Join-Path $DEST_DIR "YourHour Usage Data Sheet.xls"
if (-not (Test-Path $DEST_DIR)) { New-Item -ItemType Directory -Path $DEST_DIR | Out-Null }

& $ADB -s $SERIAL pull $REMOTE_XLS $dest | Out-Null

if ((Test-Path $dest) -and ((Get-Item $dest).Length -gt 10000)) {
    $size = (Get-Item $dest).Length
    Log "OK: XLS salvo em $dest ($size bytes)"
} else {
    Log "ERRO: pull do XLS falhou ou arquivo vazio"
    exit 1
}

# devolve controle de tela ao sistema (2 min sem uso apaga, mesmo no carregador)
& $ADB -s $SERIAL shell svc power stayon false
Log "=== fim com sucesso ==="
