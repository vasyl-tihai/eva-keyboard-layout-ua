# Evelina keyboard layout installer (Windows 10/11, x64 or x86).
# Copies the layout DLL, registers it and adds it to the Ukrainian input language.
# Run install.cmd (it asks for administrator rights). Use -DryRun to see what would be done.
param([switch]$DryRun)
$ErrorActionPreference = 'Stop'
$Name = 'Evelina'
$Text = 'Ukrainian (Evelina 4.0)'
$Lang = '0422'
$Root = 'HKLM:\SYSTEM\CurrentControlSet\Control\Keyboard Layouts'
$Here = Split-Path -Parent $MyInvocation.MyCommand.Path

if ($env:PROCESSOR_ARCHITECTURE -eq 'ARM64' -or $env:PROCESSOR_ARCHITEW6432 -eq 'ARM64') {
    Write-Host 'ARM64 Windows is not supported by this package.'; exit 1
}
if ([Environment]::Is64BitOperatingSystem -and -not [Environment]::Is64BitProcess) {
    Write-Host 'Please run this script from 64-bit PowerShell (use install.cmd).'; exit 1
}

# Reuse our registry key if the layout is already installed, otherwise take a free one.
$Key = $null
$UsedIds = @()
foreach ($k in Get-ChildItem $Root) {
    $p = Get-ItemProperty $k.PSPath
    if ($p.'Layout Id') { $UsedIds += $p.'Layout Id'.ToLower() }
    if ($p.'Layout File' -eq "$Name.dll") { $Key = $k.PSChildName }
}
$IsNew = -not $Key
if ($IsNew) {
    foreach ($n in 0..15) {
        $candidate = ('a0{0:x2}{1}' -f $n, $Lang)
        if (-not (Test-Path "$Root\$candidate")) { $Key = $candidate; break }
    }
    if (-not $Key) { Write-Host 'No free registry slot for a custom layout.'; exit 1 }
}
$Id = $null
if (-not $IsNew) { $Id = (Get-ItemProperty "$Root\$Key").'Layout Id' }
if (-not $Id) {
    foreach ($n in 0xC0..0xFF) {
        $candidate = '{0:x4}' -f $n
        if ($UsedIds -notcontains $candidate) { $Id = $candidate; break }
    }
}
$Tip = ('{0}:{1}' -f $Lang, $Key).ToUpper()

if ([Environment]::Is64BitOperatingSystem) {
    $Copies = @(@("$Here\amd64\$Name.dll", "$env:SystemRoot\System32\$Name.dll"),
                @("$Here\wow64\$Name.dll", "$env:SystemRoot\SysWOW64\$Name.dll"))
} else {
    $Copies = @(,@("$Here\i386\$Name.dll", "$env:SystemRoot\System32\$Name.dll"))
}

Write-Host "Layout:       $Text"
Write-Host "Registry key: $Root\$Key (Layout Id $Id)"
foreach ($c in $Copies) { Write-Host "Copy:         $($c[0]) -> $($c[1])" }
Write-Host "Input tip:    $Tip"
if ($DryRun) { Write-Host 'Dry run: nothing was changed.'; exit 0 }

foreach ($c in $Copies) { Copy-Item -Path $c[0] -Destination $c[1] -Force }
if (-not (Test-Path "$Root\$Key")) { New-Item -Path "$Root\$Key" | Out-Null }
Set-ItemProperty "$Root\$Key" -Name 'Layout File' -Value "$Name.dll"
Set-ItemProperty "$Root\$Key" -Name 'Layout Text' -Value $Text
Set-ItemProperty "$Root\$Key" -Name 'Layout Id' -Value $Id

# Add the layout to the Ukrainian input language of the current user.
try {
    $list = Get-WinUserLanguageList
    $uk = $list | Where-Object { $_.LanguageTag -like 'uk*' } | Select-Object -First 1
    if (-not $uk) { $list.Add('uk-UA'); $uk = $list | Where-Object { $_.LanguageTag -like 'uk*' } | Select-Object -First 1 }
    if ($uk.InputMethodTips -notcontains $Tip) {
        $uk.InputMethodTips.Add($Tip)
        Set-WinUserLanguageList $list -Force
    }
    Write-Host 'Done. Switch to it with Win+Space: "Ukrainian (Evelina 4.0)".'
} catch {
    Write-Host 'The layout is installed. Add it by hand: Settings > Time & language > Language & region >'
    Write-Host 'Ukrainian > Language options > Add a keyboard > Ukrainian (Evelina 4.0).'
}
Write-Host 'If it does not appear in the list, sign out and sign in again.'
