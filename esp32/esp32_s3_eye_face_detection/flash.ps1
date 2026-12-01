param(
  [Parameter(Mandatory = $true)]
  [string]$EspWhoPath,

  [string]$Port
)

$ErrorActionPreference = "Stop"

$espWhoRoot = Resolve-Path -LiteralPath $EspWhoPath -ErrorAction Stop
$examplePath = Join-Path $espWhoRoot "examples\human_face_recognition"

if (-not (Test-Path -LiteralPath $examplePath -PathType Container)) {
  throw "ESP-WHO human_face_recognition example not found at: $examplePath"
}

if (-not (Get-Command idf.py -ErrorAction SilentlyContinue)) {
  throw "idf.py was not found. Run this script from an ESP-IDF PowerShell environment."
}

$env:IDF_EXTRA_ACTIONS_PATH = Join-Path $espWhoRoot "tools"

Push-Location $examplePath
try {
  & idf.py "-DSDKCONFIG_DEFAULTS=sdkconfig.bsp.esp32_s3_eye" "set-target" "esp32s3"
  if ($LASTEXITCODE -ne 0) {
    exit $LASTEXITCODE
  }

  $flashArgs = @()
  if ($Port) {
    $flashArgs += @("-p", $Port)
  }
  $flashArgs += @("flash", "monitor")

  & idf.py @flashArgs
  exit $LASTEXITCODE
}
finally {
  Pop-Location
}
