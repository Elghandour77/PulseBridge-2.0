# Convert the Study A manuscript to PDF with Microsoft Word (run after build_paper.py).
$docx = Join-Path $PSScriptRoot "..\IEEE_Word\PulseBridge2_StudyA_Manuscript.docx" | Resolve-Path
$pdf = Join-Path $PSScriptRoot "..\PDF\PulseBridge2_StudyA_Manuscript.pdf"
$word = New-Object -ComObject Word.Application
$word.Visible = $false
try {
    $doc = $word.Documents.Open($docx.Path, $false, $true)
    $doc.SaveAs([ref]([System.IO.Path]::GetFullPath($pdf)), [ref]17)
    "pages: " + $doc.ComputeStatistics(2)
    $doc.Close([ref]0)
} finally { $word.Quit() }
