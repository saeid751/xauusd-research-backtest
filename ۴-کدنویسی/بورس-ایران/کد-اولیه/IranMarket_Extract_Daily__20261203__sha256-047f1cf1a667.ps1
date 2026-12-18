$ErrorActionPreference = "Stop"

$base = Join-Path $env:USERPROFILE "Documents\IranMarketData"
$folder = Join-Path $base "History"
$masterPath = Join-Path $base "MasterStocks.csv"

if (-not (Test-Path $masterPath)) {
    throw "MasterStocks.csv not found: $masterPath"
}
if (-not (Test-Path $folder)) {
    New-Item -ItemType Directory -Path $folder -Force | Out-Null
}

$master = @(Import-Csv -LiteralPath $masterPath)
if ($master.Count -eq 0) {
    throw "MasterStocks.csv is empty."
}

$log = Join-Path $base ("Progress_" + (Get-Date -Format "yyyyMMdd_HHmmss") + ".txt")

$nSkip = 0
$nSuccess = 0
$nFailed = 0
$nInvalid = 0
$nAttempted = 0
$failedNames = @()

function Test-IranHistory {
    param(
        [string]$Path,
        [string]$Code
    )

    try {
        $doc = Get-Content -LiteralPath $Path -Raw | ConvertFrom-Json
        $rows = @($doc.closingPriceDaily)
        if ($rows.Count -eq 0) { return $false }

        $codes = @($rows | ForEach-Object { [string]$_.insCode } | Sort-Object -Unique)
        $dates = @($rows | ForEach-Object { [string]$_.dEven } | Sort-Object -Unique)

        $missing = @($rows | Where-Object {
            $null -eq $_.pClosing -or
            [string]::IsNullOrWhiteSpace([string]$_.dEven)
        }).Count

        return (
            $codes.Count -eq 1 -and
            $codes[0] -eq $Code -and
            $dates.Count -eq $rows.Count -and
            $missing -eq 0
        )
    }
    catch {
        return $false
    }
}

"START: $(Get-Date)" | Set-Content -LiteralPath $log -Encoding UTF8

foreach ($s in $master) {
    $name = ([string]$s.lva).Trim()
    $code = ([string]$s.insCode).Trim()

    if ([string]::IsNullOrWhiteSpace($name) -or [string]::IsNullOrWhiteSpace($code)) {
        $nInvalid++
        $failedNames += "MASTER ROW INVALID"
        Add-Content -LiteralPath $log "MASTER ROW INVALID"
        continue
    }

    $safe = $name
    foreach ($ch in [IO.Path]::GetInvalidFileNameChars()) {
        $safe = $safe.Replace([string]$ch, "_")
    }

    $path = Join-Path $folder ($safe + ".json")

    if (Test-Path -LiteralPath $path) {
        if (Test-IranHistory -Path $path -Code $code) {
            $nSkip++
        }
        else {
            $nInvalid++
            $failedNames += "$name : EXISTING FILE INVALID"
            Add-Content -LiteralPath $log "$name | EXISTING FILE INVALID"
        }
        continue
    }

    $nAttempted++
    $ok = $false
    $temp = $path + ".tmp"

    for ($attempt = 1; $attempt -le 3; $attempt++) {
        try {
            $url = "https://cdn.tsetmc.com/api/ClosingPrice/GetClosingPriceDailyList/$code/2000"
            $data = Invoke-RestMethod -Uri $url -TimeoutSec 30 -ErrorAction Stop
            $rows = @($data.closingPriceDaily)

            if ($rows.Count -eq 0) {
                throw "NO HISTORY DATA"
            }

            $codes = @($rows | ForEach-Object { [string]$_.insCode } | Sort-Object -Unique)
            $dates = @($rows | ForEach-Object { [string]$_.dEven } | Sort-Object -Unique)

            $missing = @($rows | Where-Object {
                $null -eq $_.pClosing -or
                [string]::IsNullOrWhiteSpace([string]$_.dEven)
            }).Count

            if ($codes.Count -ne 1 -or $codes[0] -ne $code) {
                throw "CODE MISMATCH"
            }
            if ($dates.Count -ne $rows.Count -or $missing -gt 0) {
                throw "DATA QUALITY ERROR"
            }

            $json = ConvertTo-Json -InputObject $data -Depth 20
            Set-Content -LiteralPath $temp -Value $json -Encoding UTF8

            if (-not (Test-IranHistory -Path $temp -Code $code)) {
                throw "SAVED FILE VALIDATION FAILED"
            }

            if (Test-Path -LiteralPath $path) {
                throw "DESTINATION FILE ALREADY EXISTS; NOT OVERWRITTEN"
            }

            Move-Item -LiteralPath $temp -Destination $path -ErrorAction Stop
            $nSuccess++
            $ok = $true
            Add-Content -LiteralPath $log "$name | ROWS=$($rows.Count) | SUCCESS"
            break
        }
        catch {
            Remove-Item -LiteralPath $temp -Force -ErrorAction SilentlyContinue
            Add-Content -LiteralPath $log "$name | ATTEMPT=$attempt | ERROR=$($_.Exception.Message)"
            Start-Sleep -Seconds 3
        }
    }

    if (-not $ok) {
        $nFailed++
        $failedNames += $name
        Add-Content -LiteralPath $log "$name | FINAL FAILED"
    }

    $done = $nSkip + $nSuccess + $nFailed + $nInvalid

    if (($done % 10) -eq 0) {
        $percent = [math]::Min(100, [math]::Round(($done / $master.Count) * 100))
        $status = "$done / $($master.Count) | NEW SUCCESS=$nSuccess | FAILED=$nFailed"
        Write-Progress -Activity "Iran Market Extraction" -Status $status -PercentComplete $percent
        Add-Content -LiteralPath $log "PROGRESS=$done | SUCCESS=$nSuccess | FAILED=$nFailed"
    }

    Start-Sleep -Milliseconds 400
}

$reportLines = @(
    "DAILY EXTRACTION FINAL REPORT"
    "MASTER SYMBOLS=$($master.Count)"
    "EXISTING VALID SKIPPED=$nSkip"
    "NEW SUCCESS=$nSuccess"
    "FAILED=$nFailed"
    "INVALID EXISTING=$nInvalid"
    "NEW SYMBOLS ATTEMPTED=$nAttempted"
    "LOG FILE=$log"
    "FAILED SYMBOLS:"
)
if ($failedNames.Count -gt 0) {
    $reportLines += $failedNames
}

$report = $reportLines -join [Environment]::NewLine
Add-Content -LiteralPath $log $report
Set-Clipboard -Value $report
Write-Progress -Activity "Iran Market Extraction" -Completed
Write-Output $report
Write-Host "REPORT COPIED"

