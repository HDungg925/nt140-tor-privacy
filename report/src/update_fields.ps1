# Mở file .docx bằng Microsoft Word, cập nhật Mục lục / Danh mục hình / Danh mục bảng,
# lưu lại và xuất thêm bản PDF cùng tên.
# Chạy: powershell -ExecutionPolicy Bypass -File update_fields.ps1 ..\BaoCao_GiuaKy_Nhom6.docx
param([Parameter(Mandatory = $true)][string]$Docx)
$path = (Resolve-Path $Docx).Path
$pdf = [IO.Path]::ChangeExtension($path, ".pdf")
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
    $doc = $word.Documents.Open($path)
    $doc.Fields.Update() | Out-Null
    foreach ($t in $doc.TablesOfContents) { $t.Update() }
    $doc.Repaginate()
    foreach ($t in $doc.TablesOfContents) { $t.UpdatePageNumbers() }
    $doc.Save()
    $doc.ExportAsFixedFormat($pdf, 17)   # 17 = wdExportFormatPDF
    Write-Output ("Pages: " + $doc.ComputeStatistics(2))
    $doc.Close()
    Write-Output "Updated: $path"
    Write-Output "PDF: $pdf"
}
finally {
    $word.Quit()
}
