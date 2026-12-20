@echo off
setlocal
cd /d "%~dp0"
 echo Stud'n Play - Optional LAN firewall rule
 echo Run this file as administrator. Use only on a trusted Private network.
 powershell.exe -NoProfile -Command "$ErrorActionPreference='Stop'; $p=Read-Host 'Enter port shown by launcher [3000]'; if (-not $p) {$p='3000'}; $n=0; if (-not [int]::TryParse($p,[ref]$n) -or $n -lt 1 -or $n -gt 65535) {throw 'Invalid port'}; $name='StudNPlay-LAN-'+$n; if (Get-NetFirewallRule -Name $name -ErrorAction SilentlyContinue) {Remove-NetFirewallRule -Name $name}; New-NetFirewallRule -Name $name -DisplayName ('Stud n Play LAN TCP '+$n) -Direction Inbound -Action Allow -Protocol TCP -LocalPort $n -RemoteAddress LocalSubnet -Profile Private | Out-Null; Write-Host 'Private local subnet rule added.'"
 if errorlevel 1 echo Could not add rule. Right-click this file and choose Run as administrator.
 pause
