# 探测 COM 单位 — 精确写入 + 读回
$pp = New-Object -ComObject PowerPoint.Application
$pp.Visible = -1
$pres = $pp.Presentations.Add()
$slide = $pres.Slides.Add(1, 1) | Out-Null
$slide = $pres.Slides.Item(1)

# 两个 shape
$sh1 = $slide.Shapes.AddShape(1, 50, 50, 200, 100)  # Rectangle
$sh2 = $slide.Shapes.AddShape(1, 50, 180, 200, 100)

$seq = $slide.TimeLine.MainSequence

# 给 sh1 加 Fade, dur=0.15, delay=0
$e1 = $seq.AddEffect($sh1, 2, 3, 0)
$e1.Timing.Duration = [double]0.15
$e1.Timing.TriggerDelayTime = [double]0

# 给 sh2 加 Fade, dur=0.15, delay=0.04
$e2 = $seq.AddEffect($sh2, 2, 3, 0)
$e2.Timing.Duration = [double]0.15
$e2.Timing.TriggerDelayTime = [double]0.04

Write-Host "=== 写入后立即读回 ==="
Write-Host "sh1 EffectType=$($e1.EffectType)  Dur_set=0.15  Dur_read=$($e1.Timing.Duration)  Delay_set=0  Delay_read=$($e1.Timing.TriggerDelayTime)"
Write-Host "sh2 EffectType=$($e2.EffectType)  Dur_set=0.15  Dur_read=$($e2.Timing.Duration)  Delay_set=0.04  Delay_read=$($e2.Timing.TriggerDelayTime)"

# 换 dur=1.2 再测一次（大值）
$e1.Timing.Duration = [double]1.2
$e2.Timing.Duration = [double]1.2
Write-Host "`n=== Duration=1.2 ==="
Write-Host "sh1 Dur_read=$($e1.Timing.Duration)"
Write-Host "sh2 Dur_read=$($e2.Timing.Duration)"

# 换 delay=40ms 探测单位
$e2.Timing.TriggerDelayTime = [double]40
Write-Host "`n=== Delay=40 (我们之前设的 0.04*1000) ==="
Write-Host "sh2 Delay_read=$($e2.Timing.TriggerDelayTime)"

# 换 delay=0.4
$e2.Timing.TriggerDelayTime = [double]0.4
Write-Host "`n=== Delay=0.4 ==="
Write-Host "sh2 Delay_read=$($e2.Timing.TriggerDelayTime)"

# 换 delay=400
$e2.Timing.TriggerDelayTime = [double]400
Write-Host "`n=== Delay=400 ==="
Write-Host "sh2 Delay_read=$($e2.Timing.TriggerDelayTime)"

$pres.Close()
$pp.Quit()
