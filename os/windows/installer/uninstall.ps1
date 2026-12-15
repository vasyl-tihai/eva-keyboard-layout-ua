# Removes the Evelina keyboard layout installed by install.ps1.
param([switch]$DryRun)
$ErrorActionPreference = 'Stop'
$Name = 'Evelina'
$Root = 'HKLM:\SYSTEM\CurrentControlSet\Control\Keyboard Layouts'
$Keys = @(Get-ChildItem $Root | Where-Object { (Get-ItemProperty $_.PSPath).'Layout File' -eq "$Name.dll" })
if (-not $Keys) { Write-Host 'Evelina is not installed.'; exit 0 }
foreach ($k in $Keys) {
    $Tip = ('0422:{0}' -f $k.PSChildName).ToUpper()
    Write-Host "Remove: $($k.Name), input tip $Tip"
    if ($DryRun) { continue }
    try {
        $list = Get-WinUserLanguageList
        $changed = $false
        foreach ($l in $list) { if ($l.InputMethodTips -contains $Tip) { [void]$l.InputMethodTips.Remove($Tip); $changed = $true } }
        if ($changed) { Set-WinUserLanguageList $list -Force }
    } catch { Write-Host 'Could not update the language list; remove the keyboard in Settings by hand.' }
    Remove-Item $k.PSPath -Recurse -Force
}
if ($DryRun) { Write-Host 'Dry run: nothing was changed.'; exit 0 }
foreach ($f in "$env:SystemRoot\System32\$Name.dll", "$env:SystemRoot\SysWOW64\$Name.dll") {
    if (Test-Path $f) { try { Remove-Item $f -Force } catch { Write-Host "$f is in use; it will go away after you sign out and delete it." } }
}
Write-Host 'Done.'
