$ErrorActionPreference = 'Stop'
$appendixRoot = 'D:\SLIIT\Year 02\Semester 01\SE\Project\identity-issuance-service(Project)\tmp\final-report\desktop-appendix'
Write-Output 'Starting Word for appendix verification'
$appendixWord = New-Object -ComObject Word.Application
$appendixWord.Visible = $false
$appendixWord.DisplayAlerts = 0
try {
 $appendixWord.AutomationSecurity = 3
 $appendixWord.Options.UpdateLinksAtOpen = $false
 $appendixWord.Options.ConfirmConversions = $false
 $appendixWord.WordBasic.DisableAutoMacros(1) | Out-Null
 Write-Output 'Rendering original Desktop layout'
 $appendixBaseline = $appendixWord.Documents.OpenNoRepairDialog(($appendixRoot + '\desktop-original.docx'), $false, $true, $false, '', '', $false, '', '', 0, 65001, $false, $true, 0, $true)
 $appendixBaseline.Repaginate()
 $appendixBaseline.ExportAsFixedFormat(($appendixRoot + '\desktop-original.pdf'), 17)
 Write-Output ('Original pages: ' + $appendixBaseline.ComputeStatistics(2))
 $appendixBaseline.Close(0)
 Write-Output 'Updating appendix and contents'
 $appendixDoc = $appendixWord.Documents.OpenNoRepairDialog(($appendixRoot + '\desktop-with-appendix.docx'), $false, $true, $false, '', '', $false, '', '', 0, 65001, $false, $true, 0, $true)
 $appendixDoc.Fields.Update() | Out-Null
 foreach ($appendixToc in $appendixDoc.TablesOfContents) { $appendixToc.Update() }
 $appendixDoc.Repaginate()
 $appendixDoc.SaveAs2(($appendixRoot + '\word-refreshed-desktop.docx'),16)
 $appendixDoc.ExportAsFixedFormat(($appendixRoot + '\desktop-with-appendix.pdf'),17)
 Write-Output ('Final pages: ' + $appendixDoc.ComputeStatistics(2))
 $appendixDoc.Close(0)
} finally { $appendixWord.Quit() }
