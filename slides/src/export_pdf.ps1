# Xuất file .pptx sang PDF bằng Microsoft PowerPoint (Windows).
# Chạy: powershell -ExecutionPolicy Bypass -File export_pdf.ps1 ..\Slide_Nhom6_Tor.pptx
param([Parameter(Mandatory = $true)][string]$Pptx)
$path = (Resolve-Path $Pptx).Path
$pdf = [IO.Path]::ChangeExtension($path, ".pdf")
$app = New-Object -ComObject PowerPoint.Application
try {
    $pres = $app.Presentations.Open($path, $true, $false, $false)  # ReadOnly, Untitled, WithWindow=false
    $pres.SaveAs($pdf, 32)   # 32 = ppSaveAsPDF
    Write-Output ("Slides: " + $pres.Slides.Count)
    $pres.Close()
    Write-Output "PDF: $pdf"
}
finally {
    $app.Quit()
}
