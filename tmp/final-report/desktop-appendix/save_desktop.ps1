$ErrorActionPreference = 'Stop'
$appendixStage = $PSScriptRoot
$desktopReport = 'C:\Users\Aakil\Desktop\2026-Y2-S1-MTR-02_Final_Report_With_Appendix.docx'
$desktopPdf = 'C:\Users\Aakil\Desktop\2026-Y2-S1-MTR-02_Final_Report_With_Appendix.pdf'
$stagedDocx = Join-Path $appendixStage 'desktop-final.docx'
$stagedPdf = Join-Path $appendixStage 'desktop-with-appendix.pdf'
if ((Test-Path -LiteralPath $desktopReport) -or (Test-Path -LiteralPath $desktopPdf)) { throw 'Output name already exists; no files overwritten.' }
Copy-Item -LiteralPath $stagedDocx -Destination $desktopReport
Copy-Item -LiteralPath $stagedPdf -Destination $desktopPdf
foreach ($pair in @(@($stagedDocx, $desktopReport), @($stagedPdf, $desktopPdf))) {
    if ((Get-FileHash -LiteralPath $pair[0] -Algorithm SHA256).Hash -ne (Get-FileHash -LiteralPath $pair[1] -Algorithm SHA256).Hash) { throw 'Saved file verification failed.' }
}
Write-Output 'Saved and verified Desktop DOCX and PDF.'
