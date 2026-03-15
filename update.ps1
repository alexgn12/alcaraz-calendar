# update.ps1 — Actualiza el HTML de Google en la API
# Uso: ./update.ps1 [ruta_al_html]
# Ejemplo: ./update.ps1 google.html

param(
    [string]$HtmlFile = "google.html",
    [string]$ApiUrl   = "http://localhost:8000"
)

if (-not (Test-Path $HtmlFile)) {
    Write-Host "❌ No se encontró: $HtmlFile" -ForegroundColor Red
    Write-Host ""
    Write-Host "Pasos:"
    Write-Host "  1. Abre Chrome y busca 'carlos alcaraz'"
    Write-Host "  2. Cuando veas el panel de partidos, pulsa Ctrl+S"
    Write-Host "  3. Guarda como 'Página web, solo HTML' → google.html"
    Write-Host "  4. Vuelve a ejecutar este script"
    exit 1
}

Write-Host "📄 Leyendo $HtmlFile..." -ForegroundColor Cyan
$html = Get-Content $HtmlFile -Raw -Encoding UTF8

Write-Host "📤 Enviando a $ApiUrl/upload-html..." -ForegroundColor Cyan
$body = ConvertTo-Json @{html = $html} -Compress

try {
    $resp = Invoke-RestMethod -Uri "$ApiUrl/upload-html" `
        -Method POST `
        -ContentType "application/json; charset=utf-8" `
        -Body $body

    Write-Host ""
    Write-Host "✅ Actualizado correctamente" -ForegroundColor Green
    Write-Host "   Partidos encontrados: $($resp.matches_found)"
    foreach ($m in $resp.matches) {
        Write-Host "   → $m" -ForegroundColor Yellow
    }
} catch {
    Write-Host "❌ Error: $_" -ForegroundColor Red
}