# 探测 PowerPoint 切换效果可用枚举值
$pp = New-Object -ComObject PowerPoint.Application
$pp.Visible = -1

$empty = $pp.Presentations.Add()
$slide = $empty.Slides.Add(1, 1) | Out-Null
$slide = $empty.Slides.Item(1)

$valid = @()
for ($v = 0; $v -le 80; $v++) {
    try {
        $slide.SlideShowTransition.EntryEffect = $v
        $valid += $v
        Write-Host "  $v = OK"
    } catch {
        # skip
    }
}

Write-Host "`n可用值: $($valid -join ', ')"
$empty.Close()
$pp.Quit()
