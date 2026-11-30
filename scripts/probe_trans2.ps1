# 探测新版 PowerPoint 的切换效果枚举
$pp = New-Object -ComObject PowerPoint.Application
$pp.Visible = -1
$pres = $pp.Presentations.Add()
$slide = $pres.Slides.Add(1, 1) | Out-Null
$slide = $pres.Slides.Item(1)

Write-Host "=== 探测 PpEntryEffect 有效范围 ==="
$ok = @()
for ($v = 0; $v -le 100; $v++) {
    try {
        $slide.SlideShowTransition.EntryEffect = $v
        # 读回来确认 PowerPoint 真的存了
        $back = $slide.SlideShowTransition.EntryEffect
        if ($back -eq $v) { $ok += $v; Write-Host "  $v = OK" }
        else { Write-Host "  $v = 设置了但读回 $back" }
    } catch {
        # 无效，跳过
    }
}
Write-Host "`n可用值: $($ok -join ', ')"

# 再试试字符串名（PPT 新版本可能支持名字）
Write-Host "`n=== 尝试其他方式设置切换 ==="
try {
    # 用 bool 属性（ppEffectDefault 等）
    $slide.SlideShowTransition.FadeSmoothly = -1  # msoTrue
    Write-Host "FadeSmoothly bool OK"
} catch { Write-Host "FadeSmoothly FAIL: $_" }

try {
    $slide.SlideShowTransition.FadeThroughBlack = -1
    Write-Host "FadeThroughBlack bool OK"
} catch {}

try {
    $slide.SlideShowTransition.Speed = 2  # med
    Write-Host "Speed OK: $($slide.SlideShowTransition.Speed)"
} catch {}

$pres.Close()
$pp.Quit()
