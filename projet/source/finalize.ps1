# Ouvre le .docx dans Word, met a jour la table des matieres et les champs, enregistre et exporte en PDF.
param([string]$Docx)
$full = (Resolve-Path $Docx).Path
$pdf = [System.IO.Path]::ChangeExtension($full, ".pdf")
$w = New-Object -ComObject Word.Application
$w.Visible = $false
$w.DisplayAlerts = 0
try {
  $d = $w.Documents.Open($full)
  foreach ($t in $d.TablesOfContents) { $t.Update() }
  $d.Fields.Update() | Out-Null
  $d.Save()
  $d.ExportAsFixedFormat($pdf, 17)
  "pages: " + $d.ComputeStatistics(2)
  $d.Close()
} finally { $w.Quit() }
