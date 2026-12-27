# Changes files on drive C: and looks whether bluthund's saved list, brought up to date, says the same as Windows and as a
# list that was read again. Makes files only in a folder of its own in the temp folder and removes it at the end. Writes only
# numbers to journal.txt, no file names.
$root = Split-Path $PSScriptRoot
Set-Location -LiteralPath $root
$log = 'journal.txt'
$a = 'bench.tmp'
$b = 'bench2.tmp'
$bad = 0
function Say($text) { Write-Host $text; Add-Content -LiteralPath $log -Value $text -Encoding UTF8 }
Set-Content -LiteralPath $log -Value "bluthund $(Get-Date -Format yyyy-MM-dd)" -Encoding UTF8

function Compare-Folder($step) {
    $line = cmd /c ".\bluthund.exe C: $word 2>&1 >$a"
    $line = ($line | Where-Object { $_ }) -join ' '
    $found = @([IO.File]::ReadAllLines("$root\$a") | Where-Object { $_ } | ForEach-Object {
        $size, $path = $_ -split "`t", 2
        "$size $($path.Substring($path.IndexOf($word)))"
    } | Sort-Object)
    $real = @(@(Get-Item -LiteralPath $folder) + @(Get-ChildItem -LiteralPath $folder -Recurse -Force) | Where-Object { $_.Name.Contains($word) } | ForEach-Object {
        $size = if ($_.PSIsContainer) { 0 } else { $_.Length }
        "$size $($_.FullName.Substring($_.FullName.IndexOf($word)))"
    } | Sort-Object)
    $wrong = @(Compare-Object $real $found).Count
    if ($wrong) { $script:bad++ }
    Say "$step : $($real.Count) names, $wrong differ. $line"
}

.\bluthund.exe --again C: nothing-has-this-name 2>&1 | Out-Null
$word = 'bluthundtest' + (Get-Random -Maximum 1000000000)
$folder = Join-Path (Get-Item -LiteralPath $env:TEMP).FullName $word
New-Item -ItemType Directory $folder | Out-Null
$umlaut = [char]0xe4
foreach ($i in 1..300) { [IO.File]::WriteAllBytes("$folder\$word $i $umlaut.bin", (New-Object byte[] ($i * 37))) }
Compare-Folder 'made'
foreach ($i in 1..50) { Remove-Item -LiteralPath "$folder\$word $i $umlaut.bin" }
foreach ($i in 51..100) { Rename-Item -LiteralPath "$folder\$word $i $umlaut.bin" "$word new $i.bin" }
Compare-Folder 'removed and renamed'
New-Item -ItemType Directory "$folder\$word a\$word b" -Force | Out-Null
foreach ($i in 101..150) { Move-Item -LiteralPath "$folder\$word $i $umlaut.bin" "$folder\$word a\$word b" }
Rename-Item -LiteralPath "$folder\$word a" "$word c"
Compare-Folder 'moved, and their folder renamed'
foreach ($i in 151..200) { New-Item -ItemType HardLink -Path "$folder\$word link $i.bin" -Target "$folder\$word $i $umlaut.bin" | Out-Null }
foreach ($i in 201..250) { [IO.File]::AppendAllText("$folder\$word $i $umlaut.bin", 'x' * 5000) }
Compare-Folder 'linked and grown'
foreach ($i in 151..175) { Remove-Item -LiteralPath "$folder\$word $i $umlaut.bin" }
Compare-Folder 'one of two links removed'
Remove-Item -LiteralPath $folder -Recurse -Force
cmd /c ".\bluthund.exe C: $word >$a 2>nul"
$left = @([IO.File]::ReadAllLines("$root\$a") | Where-Object { $_ }).Count
if ($left) { $bad++ }
Say "all removed : $left names left"

# Other programs change files meanwhile, so some lines may differ here.
Write-Host 'comparing the whole drive, please wait ...'
cmd /c ".\bluthund.exe C: . >$a 2>nul & .\bluthund.exe --again C: . >$b 2>nul"
$one = New-Object 'System.Collections.Generic.HashSet[string]' (,[IO.File]::ReadAllLines("$root\$a"))
$two = New-Object 'System.Collections.Generic.HashSet[string]' (,[IO.File]::ReadAllLines("$root\$b"))
$all = $two.Count
$both = 0
foreach ($line in $two) { if ($one.Contains($line)) { $both++ } }
Say "whole drive : $all names read again, $($all - $both) not in the saved list, $($one.Count - $both) only there"
Remove-Item -LiteralPath $a, $b -ErrorAction SilentlyContinue
if ($bad) {
    Say "FAILED: $bad steps"
    Read-Host 'Finished. Press Enter to close'
} else {
    Say 'all steps right'
    & "$PSScriptRoot\bench.ps1"
}
