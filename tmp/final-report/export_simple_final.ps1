$ErrorActionPreference = 'Stop'
Write-Output 'Starting Word automation'
$reportWord = New-Object -ComObject Word.Application
Write-Output 'Word automation started'
$reportWord.Visible = $false
$reportWord.DisplayAlerts = 0
try {
 Write-Output 'Opening report'
 $reportWord.AutomationSecurity = 3
 $reportWord.Options.UpdateLinksAtOpen = $false
 $reportWord.Options.ConfirmConversions = $false
 $reportWord.WordBasic.DisableAutoMacros(1) | Out-Null
 $reportMissing = [Type]::Missing
 $reportDoc = $reportWord.Documents.OpenNoRepairDialog('D:\SLIIT\Year 02\Semester 01\SE\Project\identity-issuance-service(Project)\tmp\final-report\report-export-simple-final.docx', $false, $true, $false, '', '', $false, '', '', 0, 65001, $false, $true, 0, $true)
 Write-Output 'Updating fields'
 $reportDoc.Fields.Update() | Out-Null
 foreach ($reportToc in $reportDoc.TablesOfContents) { $reportToc.Update() }
 $reportDoc.Repaginate()
 Write-Output 'Saving refreshed report'
 $reportDoc.SaveAs2('D:\SLIIT\Year 02\Semester 01\SE\Project\identity-issuance-service(Project)\tmp\final-report\word-refreshed-simple.docx', 16)
 Write-Output 'Exporting PDF'
 $reportDoc.ExportAsFixedFormat('D:\SLIIT\Year 02\Semester 01\SE\Project\identity-issuance-service(Project)\output\final-report\2026-Y2-S1-MTR-02.pdf', 17)
 Write-Output ('Rendered pages: ' + $reportDoc.ComputeStatistics(2))
 $reportDoc.Close(0)
} finally { $reportWord.Quit() }
