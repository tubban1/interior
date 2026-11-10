# Interior task21: launch/stop user processes only. Does NOT install any Windows service.
param([switch]$Stop, [switch]$NoTunnel)
$ErrorActionPreference = 'Stop'
$repo = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$state = Join-Path $env:LOCALAPPDATA 'InteriorMCP'
$secrets = Join-Path $state 'secrets'
$bin = Join-Path $state 'bin'
$logs = Join-Path $repo 'output\task21'
$data = Join-Path $repo 'output\mcp_remote'
foreach($folder in @($state,$secrets,$bin,$logs,$data)) {
  New-Item -ItemType Directory -Path $folder -Force | Out-Null
}
$tokenPath = Join-Path $secrets 'bearer_token.txt'
$tunnelToken = 'C:\Users\i95i\mcp-workspace\_ops\interior_remote\secrets\cloudflared_token.txt'
$httpPidFile = Join-Path $logs 'http.pid'
$tunnelPidFile = Join-Path $logs 'tunnel.pid'

function Stop-OwnedProcess([string]$pidFile, [string]$marker) {
  if(-not (Test-Path $pidFile)) { return }
  $saved = (Get-Content $pidFile -Raw).Trim()
  if($saved -match '^\d+$') {
    $proc = Get-CimInstance Win32_Process -Filter "ProcessId=$saved" -ErrorAction SilentlyContinue
    if($proc -and $proc.CommandLine -and $proc.CommandLine.Contains($marker)) {
      Stop-Process -Id ([int]$saved) -ErrorAction Stop
      Write-Output "Stopped $marker PID $saved"
    }
  }
  Remove-Item $pidFile -Force
}
if($Stop) {
  Stop-OwnedProcess $tunnelPidFile 'cloudflared'
  Stop-OwnedProcess $httpPidFile 'run_server.py'
  return
}
if(-not (Test-Path $tokenPath)) {
  $bytes = New-Object byte[] 48
  $rng = [System.Security.Cryptography.RandomNumberGenerator]::Create()
  try { $rng.GetBytes($bytes) } finally { $rng.Dispose() }
  [System.IO.File]::WriteAllText($tokenPath, [Convert]::ToBase64String($bytes),
                               [System.Text.Encoding]::ASCII)
}
& icacls.exe $tokenPath '/inheritance:r' '/grant:r' "$($env:USERDOMAIN)\$($env:USERNAME):F" | Out-Null
if($LASTEXITCODE -ne 0) { throw 'Could not restrict bearer token file permissions' }
if(Test-Path $tunnelToken) {
  & icacls.exe $tunnelToken '/inheritance:r' '/grant:r' "$($env:USERDOMAIN)\$($env:USERNAME):F" | Out-Null
  if($LASTEXITCODE -ne 0) { throw 'Could not restrict tunnel token file permissions' }
}
$catalog = Join-Path $data 'catalog_index.json'
if(-not (Test-Path $catalog)) {
  Copy-Item (Join-Path $repo 'output\mcp\catalog_index.json') $catalog -ErrorAction Stop
}
$env:INTERIOR_MCP_DATA_ROOT = $data
$env:INTERIOR_MCP_TOKEN_FILE = $tokenPath
$py = 'C:\Python314\python.exe'
if(-not (Test-Path $py)) { throw 'Windows system Python 3.14 was not found' }
$existing = if(Test-Path $httpPidFile) {
  $oldId = (Get-Content $httpPidFile -Raw).Trim()
  Get-Process -Id ([int]$oldId) -ErrorAction SilentlyContinue
} else { $null }
if(-not $existing) {
  $entry = Join-Path $repo 'mcp\run_server.py'
  $p = Start-Process -FilePath $py -ArgumentList @('-B','-u',"$entry",'--transport','http','--host','127.0.0.1','--port','18765') -WorkingDirectory $repo -PassThru -WindowStyle Hidden -RedirectStandardOutput (Join-Path $logs 'http.stdout.log') -RedirectStandardError (Join-Path $logs 'http.stderr.log')
  [System.IO.File]::WriteAllText($httpPidFile, [string]$p.Id)
  Write-Output "Interior HTTP started PID $($p.Id), 127.0.0.1:18765"
} else {
  Write-Output "Interior HTTP already running PID $($existing.Id)"
}
if(-not $NoTunnel) {
  $cloudflared = Join-Path (Split-Path $repo -Parent) '_ops\interior_remote\bin\cloudflared.exe'
  if(-not (Test-Path $cloudflared)) { throw 'cloudflared.exe not found in the approved outside-repository ops directory' }
  if(-not (Test-Path $tunnelToken)) { throw 'Tunnel token is not provisioned outside the repository' }
  $existingTunnel = if(Test-Path $tunnelPidFile) {
    $oldTunnel = (Get-Content $tunnelPidFile -Raw).Trim()
    Get-Process -Id ([int]$oldTunnel) -ErrorAction SilentlyContinue
  } else { $null }
  if(-not $existingTunnel) {
    $p = Start-Process -FilePath $cloudflared -ArgumentList @('tunnel','--loglevel','warn','run','--token-file',"$tunnelToken") -WorkingDirectory $state -PassThru -WindowStyle Hidden -RedirectStandardOutput (Join-Path $logs 'tunnel.stdout.log') -RedirectStandardError (Join-Path $logs 'tunnel.stderr.log')
    [System.IO.File]::WriteAllText($tunnelPidFile, [string]$p.Id)
    Write-Output "Cloudflare Tunnel started PID $($p.Id)"
  }
}
