# Prepare two exclusive, locally stored folders in the current user's real Documents.
$ErrorActionPreference = 'Stop'
$docs = [Environment]::GetFolderPath('MyDocuments')
$profileDir = [Environment]::GetFolderPath('UserProfile')
$expected = Join-Path $profileDir 'Documents'
if (!$docs -or $docs -ne $expected -or !(Test-Path -LiteralPath $docs -PathType Container)) {
    throw 'Documents is missing or redirected. Use a local synthetic test profile and record the mismatch.'
}
for ($d = Get-Item -LiteralPath $docs; $null -ne $d; $d = $d.Parent) {
    if ($d.Attributes -band [IO.FileAttributes]::ReparsePoint) { throw 'Redirected Documents path.' }
}
$output = Join-Path $PSScriptRoot '../../out/s004'
New-Item -ItemType Directory -Force $output | Out-Null
$manifest = Join-Path $output 'fixture-id.txt'
if (Test-Path -LiteralPath $manifest) { throw 'Fixture ID already exists. Reuse the recorded fixture or use a fresh checkout.' }
$id = [guid]::NewGuid().ToString('N')
foreach ($entry in @(@("GuideMe-Practice-$id","GuideMe-Finish-$id.txt"),@("GuideMe-Sibling-$id","GuideMe-Sibling-Marker-$id.txt"))) {
    $folder = Join-Path $docs $entry[0]
    New-Item -Path $folder -ItemType Directory -ErrorAction Stop | Out-Null
    $stream = [IO.File]::Open((Join-Path $folder $entry[1]),'CreateNew','Write','None')
    try {
        $data = [Text.Encoding]::ASCII.GetBytes('GuideMe synthetic S004 fixture.')
        $stream.Write($data,0,$data.Length)
    } finally { $stream.Dispose() }
}
$stream = [IO.File]::Open($manifest,'CreateNew','Write','None')
try {
    $data = [Text.Encoding]::ASCII.GetBytes($id)
    $stream.Write($data,0,$data.Length)
} finally { $stream.Dispose() }
Write-Output "Prepared synthetic fixture $id"
