$ErrorActionPreference = 'Stop'
$dir = 'F:\12月27日\123\finance\thesis\output'
$docx = (Get-ChildItem -LiteralPath $dir -Filter '*.docx' | Sort-Object LastWriteTime -Descending | Select-Object -First 1).FullName
if (-not $docx) { throw 'docx not found' }
$pdf = [System.IO.Path]::ChangeExtension($docx, '.pdf')
Write-Output "DOCX=$docx"

$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
    $doc = $word.Documents.Open($docx)
    $doc.Fields.Update() | Out-Null
    foreach ($toc in $doc.TablesOfContents) { $toc.Update() | Out-Null }
    $doc.Repaginate()
    $pages = $doc.ComputeStatistics(2)
    $words = $doc.ComputeStatistics(0)
    Write-Output "PAGES=$pages WORDS=$words"
    $doc.Save()
    $doc.ExportAsFixedFormat($pdf, 17)
    $doc.Close(0)
    Write-Output "PDF OK $pdf"
} finally {
    $word.Quit()
    [System.Runtime.InteropServices.Marshal]::ReleaseComObject($word) | Out-Null
}











