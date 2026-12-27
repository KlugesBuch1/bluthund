# Times bluthund on drive C: and Windows' own dir for the same search. Writes only numbers to bench.txt, no file names.
$root = Split-Path $PSScriptRoot
Set-Location -LiteralPath $root
$log = 'bench.txt'
$tmp = 'bench.tmp'
function Say($text) { Write-Host $text; Add-Content -LiteralPath $log -Value $text -Encoding UTF8 }

Set-Content -LiteralPath $log -Value "bluthund $(Get-Date -Format yyyy-MM-dd)" -Encoding UTF8
$cpu = Get-CimInstance Win32_Processor | Select-Object -First 1
$os = Get-CimInstance Win32_OperatingSystem
Say "cpu: $($cpu.Name.Trim()), $($cpu.NumberOfCores) cores"
Say "ram: $([math]::Round($os.TotalVisibleMemorySize / 1MB)) GB"
Say "windows: $($os.Caption) $($os.BuildNumber)"
$disk = Get-Partition -DriveLetter C -ErrorAction SilentlyContinue | Get-Disk -ErrorAction SilentlyContinue
$kind = Get-PhysicalDisk -ErrorAction SilentlyContinue | Where-Object DeviceId -eq $disk.Number | Select-Object -First 1
Say "disk: $($disk.FriendlyName), $($kind.MediaType), $($disk.BusType)"

# The summary goes to the error output when the hits go elsewhere.
function Bench($name, $options, $times) {
    foreach ($i in 1..$times) {
        $time = Measure-Command { cmd /c ".\bluthund.exe $options >nul 2>$tmp" }
        $line = (Get-Content -LiteralPath $tmp -Encoding UTF8 | Where-Object { $_ }) -join ' '
        Say "$name $i : $([math]::Round($time.TotalMilliseconds)) ms in all. $line"
    }
}
Bench 'first start' '--again C: invoice' 10
Bench 'later start' 'C: invoice' 10
Bench "'.dll'" 'C: .dll' 10
Bench "'e'" 'C: e' 10
foreach ($i in 1..5) {
    $last = .\bluthund.exe C: | Select-Object -Last 1
    Say "folders $i : $last"
}
foreach ($i in 1..3) {
    Write-Host 'dir is slow, please wait ...'
    $time = Measure-Command { cmd /c "dir C:\*invoice* /s /b /a >$tmp 2>nul" }
    Say "dir 'invoice' $i : $([math]::Round($time.TotalMilliseconds)) ms in all. $(@(Get-Content -LiteralPath $tmp).Count) names"
}
Remove-Item -LiteralPath $tmp -ErrorAction SilentlyContinue
Say 'done'
Read-Host 'Finished. Press Enter to close'
