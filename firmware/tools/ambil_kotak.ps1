# ambil_kotak.ps1 — ambil isi kotak hitam robot LFM X1 lewat USB, simpan ke docs\data-uji\kotak-<tanggal_jam>\.
# Robot TIDAK dinyalakan ulang (DTR/RTS dibiarkan mati), jadi boleh dijalankan kapan saja selama robot diam.
# Pakai:  & "C:\ITS\Line-Follower-Racer\firmware\tools\ambil_kotak.ps1"            (port COM7)
#         & "...\ambil_kotak.ps1" -Port COM5
#         & "...\ambil_kotak.ps1" -DariBerkas semua.txt                            (uji: pecah berkas tanpa robot)
# Hasil: status.txt (info, bat, calshow), daftar.txt, konsol.txt (+ konsol-lama.txt), jNNNN.csv tiap jalan, sNNNN.csv +
#        sNNNN.png tiap rekam simpang (perintah robot "rekam", digambar firmware\tools\gambar_simpang.py),
#        ringkasan-jalan.txt, semua.txt (keluaran mentah).
param(
  [string]$Port = 'COM7',
  [string]$Keluar = '',
  [string]$DariBerkas = ''
)
$ErrorActionPreference = 'Stop'
$utf8 = New-Object System.Text.UTF8Encoding $false
$root = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
if (-not $Keluar) { $Keluar = Join-Path $root ('docs\data-uji\kotak-' + (Get-Date -Format 'yyyy-MM-dd_HHmm')) }

function Read-Until($p, [string]$pola, [int]$diamMs, [int]$maksMs) {
  $sb = New-Object System.Text.StringBuilder
  $sw = [Diagnostics.Stopwatch]::StartNew()
  $terakhir = 0
  while ($sw.ElapsedMilliseconds -lt $maksMs) {
    $s = $p.ReadExisting()
    if ($s.Length) {
      [void]$sb.Append($s)
      $terakhir = $sw.ElapsedMilliseconds
      if ($pola -and $sb.ToString($([Math]::Max(0, $sb.Length - 200)), $([Math]::Min(200, $sb.Length))) -match $pola) { break }
    } elseif ($sw.ElapsedMilliseconds - $terakhir -gt $diamMs) { break }
    Start-Sleep -Milliseconds 20
  }
  $sb.ToString()
}

if ($DariBerkas) {
  $semua = [IO.File]::ReadAllText((Resolve-Path $DariBerkas), $utf8)
  $status = ''
} else {
  $p = New-Object System.IO.Ports.SerialPort $Port, 115200, 'None', 8, 'One'
  $p.DtrEnable = $false; $p.RtsEnable = $false; $p.ReadBufferSize = 4194304; $p.NewLine = "`n"
  $p.Encoding = $utf8
  try { $p.Open() } catch { Write-Host "GAGAL membuka $Port : $($_.Exception.Message)"; Write-Host 'Cek kabel USB, tutup Serial Monitor / Arduino IDE, lalu ulangi.'; exit 1 }
  try {
    $null = Read-Until $p '' 300 1500
    $status = ''
    foreach ($c in 'info', 'bat', 'calshow') { $p.WriteLine($c); $status += "> $c`n" + (Read-Until $p '' 400 3000) }
    if ($status -notmatch 'LFM X1') { Write-Host 'Robot tidak menjawab. Robot menyala? Program kotak hitam sudah diupload?'; exit 1 }
    Write-Host 'mengambil isi kotak hitam (bisa 1-3 menit) ...'
    $p.WriteLine('kotak semua')
    $semua = Read-Until $p '##### selesai semua|kotak hitam mati|hentikan robot dulu' 15000 900000
  } finally { $p.Close() }
}

New-Item -ItemType Directory -Force -Path $Keluar | Out-Null
[IO.File]::WriteAllText((Join-Path $Keluar 'semua.txt'), $semua, $utf8)
if ($status) { [IO.File]::WriteAllText((Join-Path $Keluar 'status.txt'), $status, $utf8) }
if ($semua -match 'kotak hitam mati|hentikan robot dulu|tidak dikenal') {
  Write-Host "Robot menjawab: $(($semua -split "`n" | Where-Object { $_ -match 'kotak' } | Select-Object -First 1).Trim())"
  exit 1
}

# pecah per bagian "##### <nama> ..." sampai "##### akhir"
$daftar = New-Object System.Collections.Generic.List[string]
$ringkas = New-Object System.Collections.Generic.List[string]
$nama = $null; $isi = $null; $jalan = 0; $simpang = 0
foreach ($baris in ($semua -split "`r?`n")) {
  if ($baris -match '^##### selesai semua') { break }
  if ($baris -match '^##### akhir') {
    if ($nama) { [IO.File]::WriteAllText((Join-Path $Keluar $nama), ($isi -join "`n") + "`n", $utf8) }
    $nama = $null; continue
  }
  if ($baris -match '^##### (\S+)\s*(.*)$') {
    $n = $Matches[1]; $ket = $Matches[2]
    if ($n -match '^(j\d{4})\.bin$') { $nama = "$($Matches[1]).csv"; $ringkas.Add("$($Matches[1]): $ket"); $jalan++ }
    elseif ($n -match '^(s\d{4})\.bin$') { $nama = "$($Matches[1]).csv"; $ringkas.Add("$($Matches[1]): $ket"); $simpang++ }
    else { $nama = $n }
    $isi = New-Object System.Collections.Generic.List[string]
    continue
  }
  if ($nama) { $isi.Add($baris) } elseif ($baris.Trim() -and $baris -notmatch '^> ') { $daftar.Add($baris) }
}
[IO.File]::WriteAllText((Join-Path $Keluar 'daftar.txt'), ($daftar -join "`n") + "`n", $utf8)
[IO.File]::WriteAllText((Join-Path $Keluar 'ringkasan-jalan.txt'), ($ringkas -join "`n") + "`n", $utf8)

$menyala = @(Select-String -Path (Join-Path $Keluar 'konsol*.txt') -Pattern '===== menyala' -ErrorAction SilentlyContinue)
Write-Host "Tersimpan di $Keluar"
Write-Host "  rekaman jalan: $jalan berkas CSV"
Write-Host "  rekam simpang: $simpang berkas CSV"
if ($simpang -gt 0) {
  $gambar = Join-Path $PSScriptRoot 'gambar_simpang.py'
  foreach ($f in (Get-ChildItem -Path $Keluar -Filter 's????.csv')) { & python $gambar $f.FullName }
}
# bahan laporan: satu berkas Excel berisi ringkasan + semua data mentah (firmware\tools\bahan_kotak.py)
try { $bahan = & python (Join-Path $PSScriptRoot 'bahan_kotak.py') $Keluar; Write-Host "  bahan Excel: $(@($bahan)[0])" }
catch { Write-Host '  bahan Excel gagal dibuat (python / openpyxl?)' }
Write-Host "  robot menyala: $($menyala.Count) kali tercatat"
foreach ($m in ($menyala | Where-Object { $_.Line -match 'BROWNOUT|PANIC|WATCHDOG' })) { Write-Host "  PERHATIKAN: $($m.Line.Trim())" }
