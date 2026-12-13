# Downloads FDA MAUDE adverse-event reports for product code NAY
# (computer-controlled surgical instrument systems, e.g. da Vinci) from the public openFDA API.
# Contacts only api.fda.gov. No API key, no login. Safe to stop and re-run: finished months are skipped.
# Run from the robot-reliability-index folder:
#   powershell -ExecutionPolicy Bypass -File .\get_maude_nay.ps1

$ErrorActionPreference = "Stop"
# API key: set it in this PowerShell window only, before running:  $env:OPENFDA_API_KEY = "your-key"
# It is never written to any file, and is hidden in error messages.
$key = $env:OPENFDA_API_KEY
if (-not $key) { Write-Host 'Set your key first:  $env:OPENFDA_API_KEY = "your-key"'; exit 1 }
$base = "https://api.fda.gov/device/event.json"
$code = "NAY"
$out  = Join-Path $PSScriptRoot "raw\maude"
New-Item -ItemType Directory -Force -Path $out | Out-Null
$doneFile = Join-Path $out "_months_done.txt"
if (-not (Test-Path $doneFile)) { New-Item -ItemType File -Path $doneFile | Out-Null }
$done = @(Get-Content $doneFile)

function Get-Api($url) {
  for ($try = 1; $try -le 5; $try++) {
    try { return Invoke-RestMethod -Uri "$url&api_key=$key" -TimeoutSec 120 }
    catch {
      $status = $null
      if ($_.Exception.Response) { $status = [int]$_.Exception.Response.StatusCode }
      if ($status -eq 404) { return $null }            # openFDA returns 404 when nothing matches
      $body = ""
      try { $body = (New-Object System.IO.StreamReader($_.Exception.Response.GetResponseStream())).ReadToEnd() } catch {}
      Write-Host "  retry $try (HTTP $status) $($body -replace [regex]::Escape($key),'***')"
      if ($status -eq 400) { break }                    # bad request: retrying won't help
      Start-Sleep -Seconds (5 * $try)
    }
  }
  throw "Failed: $url"
}

# 1) Exact aggregate tables over the full history (small files)
$aggs = @{
  "agg_product_problems" = "count=product_problems.exact&limit=1000"
  "agg_brand"            = "count=device.brand_name.exact&limit=1000"
  "agg_event_type"       = "count=event_type.exact"
  "agg_patient_problems" = "count=patient.patient_problems.exact&limit=1000"
  "agg_date_received"    = "count=date_received"
  "agg_manufacturer"     = "count=device.manufacturer_d_name.exact&limit=100"
}
foreach ($k in $aggs.Keys) {
  $f = Join-Path $out "$k.json"
  if (-not (Test-Path $f)) {
    try {
      $r = Get-Api "$base`?search=device.device_report_product_code:$code&$($aggs[$k])"
      ($r | ConvertTo-Json -Depth 6 -Compress) | Set-Content -Path $f -Encoding UTF8
      Write-Host "saved $k"
    } catch { Write-Host "SKIPPED $k : $_" }
    Start-Sleep -Milliseconds 400
  }
}

# 2) Raw records, month by month (keeps every query under openFDA's 25,000 paging limit)
$total = 0
for ($y = 2000; $y -le 2026; $y++) {
  $yearFile = Join-Path $out "nay_$y.jsonl"
  for ($m = 1; $m -le 12; $m++) {
    $tag = "{0}-{1:D2}" -f $y, $m
    if ($done -contains $tag) { continue }
    $start = Get-Date -Year $y -Month $m -Day 1
    if ($start -gt (Get-Date)) { break }
    $end = $start.AddMonths(1).AddDays(-1)
    $q = "search=device.device_report_product_code:$code+AND+date_received:[$($start.ToString('yyyyMMdd'))+TO+$($end.ToString('yyyyMMdd'))]"
    $skip = 0; $n = 0
    while ($true) {
      $r = Get-Api "$base`?$q&limit=1000&skip=$skip"
      if ($null -eq $r -or $r.results.Count -eq 0) { break }
      $sb = New-Object System.Text.StringBuilder
      foreach ($e in $r.results) {
        $rec = [ordered]@{
          report_number        = $e.report_number
          date_received        = $e.date_received
          date_of_event        = $e.date_of_event
          event_type           = $e.event_type
          type_of_report       = $e.type_of_report
          report_source_code   = $e.report_source_code
          adverse_event_flag   = $e.adverse_event_flag
          product_problem_flag = $e.product_problem_flag
          product_problems     = $e.product_problems
          remedial_action      = $e.remedial_action
          device = @($e.device | ForEach-Object { [ordered]@{
              brand_name = $_.brand_name; generic_name = $_.generic_name; model_number = $_.model_number
              manufacturer = $_.manufacturer_d_name; product_code = $_.device_report_product_code } })
          patient_problems = @($e.patient | ForEach-Object { $_.patient_problems })
          mdr_text = @($e.mdr_text | ForEach-Object { [ordered]@{ type = $_.text_type_code; text = $_.text } })
        }
        [void]$sb.AppendLine(($rec | ConvertTo-Json -Depth 6 -Compress))
      }
      [System.IO.File]::AppendAllText($yearFile, $sb.ToString())
      $n += $r.results.Count; $skip += 1000
      Start-Sleep -Milliseconds 300
      if ($r.results.Count -lt 1000) { break }
    }
    Add-Content -Path $doneFile -Value $tag
    $total += $n
    if ($n -gt 0) { Write-Host "$tag  $n reports  (running total $total)" }
  }
}
Write-Host "Done. $total new reports saved to $out"
