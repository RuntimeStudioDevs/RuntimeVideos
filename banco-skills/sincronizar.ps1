# Clona o actualiza los repositorios del banco de skills de apoyo (solo texto).
# Uso (desde la raíz del repositorio):
#   powershell -ExecutionPolicy Bypass -File banco-skills\sincronizar.ps1            # todos
#   powershell -ExecutionPolicy Bypass -File banco-skills\sincronizar.ps1 -Id story-skills
#
# Seguridad:
# - Solo descarga archivos de texto (md, json, yaml, txt) mediante sparse-checkout: sin binarios,
#   sin código ejecutable, sin LFS. No ejecuta nada de los repositorios.
# - EXCLUYE todo lo que Claude Code (u otras herramientas) cargaría como instrucciones o
#   configuración activa: CLAUDE.md, CLAUDE.local.md, carpetas .claude/, .gemini/, .cursor/,
#   .mcp.json y settings de agentes. Así ninguna skill de terceros se activa sola en este proyecto.
# - Los clones quedan en banco-skills/externos/ (excluido de git): su contenido es de terceros,
#   con sus propias licencias, y no se sube al repositorio corporativo.
# - Escribe banco-skills/externos/_estado.json con el commit descargado de cada repo.
param([string]$Id = "")

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$cat = Get-Content (Join-Path $root "catalogo.json") -Raw -Encoding UTF8 | ConvertFrom-Json
$dest = Join-Path $root "externos"
New-Item -ItemType Directory -Force $dest | Out-Null
$env:GIT_LFS_SKIP_SMUDGE = "1"
$patterns = @(
    "*.md", "*.MD", "*.mdx", "*.json", "*.yaml", "*.yml", "*.txt", "LICENSE*",
    "!**/node_modules/**", "!**/package-lock.json", "!**/pnpm-lock.yaml",
    "!**/CLAUDE.md", "!**/CLAUDE.local.md", "!**/.claude/**", "!**/.gemini/**", "!**/.cursor/**",
    "!**/.mcp.json", "!**/.codex/**"
)
$statePath = Join-Path $dest "_estado.json"
$estado = @{}
if (Test-Path $statePath) {
    foreach ($e in (Get-Content $statePath -Raw -Encoding UTF8 | ConvertFrom-Json)) { $estado[$e.id] = $e }
}

foreach ($r in $cat.repos) {
    if ($Id -and $r.id -ne $Id) { continue }
    $dir = Join-Path (Join-Path $dest $r.category) $r.id
    $url = "https://github.com/$($r.repo).git"
    try {
        if (Test-Path (Join-Path $dir ".git")) {
            Write-Host "Actualizando $($r.repo)"
            git -C $dir sparse-checkout set --no-cone @patterns
            git -C $dir pull --depth 1 --quiet
        } else {
            Write-Host "Clonando $($r.repo)"
            New-Item -ItemType Directory -Force (Split-Path $dir) | Out-Null
            git -c core.longpaths=true clone --depth 1 --filter=blob:none --no-checkout --quiet $url $dir
            git -C $dir config core.longpaths true
            git -C $dir sparse-checkout set --no-cone @patterns
            git -C $dir checkout --quiet
        }
        $commit = git -C $dir rev-parse HEAD
        $files = (Get-ChildItem $dir -Recurse -File -Force | Where-Object FullName -notmatch '\\\.git\\').Count
        $estado[$r.id] = [pscustomobject]@{ id = $r.id; repo = $r.repo; category = $r.category; commit = $commit; files_checked_out = $files; synced_at = (Get-Date -Format o); ok = $true }
    } catch {
        Write-Warning "Fallo en $($r.repo): $_"
        $estado[$r.id] = [pscustomobject]@{ id = $r.id; repo = $r.repo; category = $r.category; commit = $null; files_checked_out = 0; synced_at = (Get-Date -Format o); ok = $false }
    }
}
@($estado.Values | Sort-Object category, id) | ConvertTo-Json -Depth 3 | Out-File $statePath -Encoding utf8
Write-Host "Listo. Estado en banco-skills/externos/_estado.json"
