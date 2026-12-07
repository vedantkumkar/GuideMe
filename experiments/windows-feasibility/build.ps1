$ErrorActionPreference = 'Stop'
$framework = Join-Path $env:WINDIR 'Microsoft.NET/Framework64/v4.0.30319'
$output = Join-Path $PSScriptRoot '../../out/s004'
New-Item -ItemType Directory -Force $output | Out-Null
$references = @('System.dll', 'System.Core.dll', 'System.Windows.Forms.dll', 'System.Drawing.dll', 'System.Web.Extensions.dll', 'WPF/WindowsBase.dll', 'WPF/UIAutomationTypes.dll', 'WPF/UIAutomationClient.dll')
$flags = $references | ForEach-Object { '/reference:' + (Join-Path $framework $_) }
$sources = Get-ChildItem -LiteralPath $PSScriptRoot -Filter '*.cs' | Sort-Object Name
& (Join-Path $framework 'csc.exe') /nologo /target:exe /platform:x64 /warnaserror+ /checked+ ("/out:" + (Join-Path $output 'GuideMeSmoke.exe')) @flags $sources.FullName
if ($LASTEXITCODE) { throw 'S004 compile failed.' }
