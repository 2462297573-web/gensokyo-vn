param(
    [string]$Project = 'C:\Users\旅行包\Documents\deepseek-harness\default-workspace\vn-demo',
    [string]$Renpy   = 'D:\renpy-8.5.3-sdk\renpy.exe',
    [string]$Warp    = '',
    [string]$OutPng  = '',
    [int]$WaitMs     = 9000
)

$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Windows.Forms | Out-Null

# renpy.exe 是个引导器：真正的窗口属于它派生出来的进程，
# 所以不能只盯着 Start-Process 返回的那个 PID，要按"启动时间之后出现的
# renpy 进程 + 有主窗口"来找。
$t0 = Get-Date
$argv = @("`"$Project`"")
if ($Warp -ne '') { $argv += @('--warp', "`"$Warp`"") }
$stub = Start-Process -FilePath $Renpy -ArgumentList $argv -PassThru
Write-Output ("launched stub pid=" + $stub.Id)

$target = $null
$deadline = (Get-Date).AddSeconds(45)
while ((Get-Date) -lt $deadline) {
    Start-Sleep -Milliseconds 400
    $target = Get-Process -Name 'renpy' -ErrorAction SilentlyContinue |
              Where-Object { $_.MainWindowHandle -ne 0 -and $_.StartTime -ge $t0.AddSeconds(-2) } |
              Sort-Object StartTime -Descending | Select-Object -First 1
    if ($target) { break }
}

if (-not $target) {
    Write-Output 'NO WINDOW FOUND'
    exit 1
}
Write-Output ("window pid=" + $target.Id + " title='" + $target.MainWindowTitle + "'")

Start-Sleep -Milliseconds $WaitMs

$before = @(Get-ChildItem -LiteralPath $Project -Filter 'screenshot*.png' -ErrorAction SilentlyContinue)

$ws = New-Object -ComObject WScript.Shell
$act = $ws.AppActivate($target.Id)
Write-Output ("appactivate=" + $act)
Start-Sleep -Milliseconds 900

[System.Windows.Forms.SendKeys]::SendWait('s')
Start-Sleep -Milliseconds 2200

$after = @(Get-ChildItem -LiteralPath $Project -Filter 'screenshot*.png' -ErrorAction SilentlyContinue)
Write-Output ("screenshots: " + $before.Count + " -> " + $after.Count)

$new = $after | Where-Object { $before.FullName -notcontains $_.FullName } |
       Sort-Object LastWriteTime -Descending | Select-Object -First 1

if ($new) {
    if ($OutPng -ne '') { Copy-Item -LiteralPath $new.FullName -Destination $OutPng -Force
                          Write-Output ("saved -> " + $OutPng) }
    else { Write-Output ("new shot: " + $new.FullName) }
} else {
    Write-Output 'NO SCREENSHOT PRODUCED'
}

Get-Process -Name 'renpy' -ErrorAction SilentlyContinue |
    Where-Object { $_.StartTime -ge $t0.AddSeconds(-2) } |
    ForEach-Object { Write-Output ("closing " + $_.Id); Stop-Process -Id $_.Id -Force }

Write-Output 'DONE'
