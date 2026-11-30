# 最干净的诊断：先清空保存，完全关闭，只打开只读看
$path = "d:\代码项目\毕业设计\defense\开题答辩_2026.pptx"
$EFF_NAMES = @{2='Fade';4='Fly';6='Split';12='Wipe';33='Expand';34='Diamond';35='Wheel';41='Random';51='Peek';53='Push';55='Dissolve';61='Zoom';71='Bounce'}

# STEP A: 清空 + 保存
Write-Host "=== STEP A: 清空 ==="
$pp = New-Object -ComObject PowerPoint.Application
$pp.Visible = -1
$pres = $pp.Presentations.Open($path, $false, $false, $false)
for ($i=1; $i -le $pres.Slides.Count; $i++) {
    $slide = $pres.Slides.Item($i)
    try {
        $seq = $slide.TimeLine.MainSequence
        while ($seq.Count -gt 0) { try{$seq.Item(1).Delete()}catch{break} }
    } catch {}
    foreach ($sh in @($slide.Shapes)) {
        try {
            $sseq = $sh.TimeLine.MainSequence
            while ($sseq.Count -gt 0) { try{$sseq.Item(1).Delete()}catch{break} }
        } catch {}
    }
    try {
        $seq = $slide.TimeLine.MainSequence
        while ($seq.Count -gt 0) { try{$seq.Item(1).Delete()}catch{break} }
    } catch {}
    Write-Host "  [$i] remaining=$($slide.TimeLine.MainSequence.Count)"
}
$pres.Save(); $pres.Close(); $pp.Quit()
[System.Runtime.Interopservices.Marshal]::ReleaseComObject($pres)|Out-Null
[System.Runtime.Interopservices.Marshal]::ReleaseComObject($pp)|Out-Null
[GC]::Collect()

# STEP B: 完全关闭 PowerPoint
Get-Process POWERPNT -ErrorAction SilentlyContinue | Stop-Process -Force
Start-Sleep -Milliseconds 1500

# STEP C: 只打开不做任何操作，检查初始状态
Write-Host "`n=== STEP C: 干净打开后（不加任何动画） ==="
$pp2 = New-Object -ComObject PowerPoint.Application
$pp2.Visible = -1
$pres2 = $pp2.Presentations.Open($path, $false, $true, $false)

for ($i=1; $i -le [Math]::Min($pres2.Slides.Count, 3); $i++) {
    $slide = $pres2.Slides.Item($i)
    try {
        $seq = $slide.TimeLine.MainSequence
        Write-Host "[Page $i] MainSequence.Count=$($seq.Count)"
        foreach ($eff in @($seq)) {
            $et = if($EFF_NAMES.ContainsKey($eff.EffectType)){$EFF_NAMES[$eff.EffectType]}else{$eff.EffectType}
            Write-Host "   $($eff.Shape.Name)  Dur=$($eff.Timing.Duration)s  Delay=$($eff.Timing.TriggerDelayTime)s  Type=$et"
        }
    } catch {}
}

# STEP D: 现在 Add 一个新动画，看结果
Write-Host "`n=== STEP D: 在干净状态下 AddEntrance 3 个 ==="
$slide = $pres2.Slides.Item(2)  # Slide 3 (背景页)
$targets = @($slide.Shapes | Where-Object { $_.Name -match 'TextBox|Rectangle' } | Select-Object -First 3)
$seq = $slide.TimeLine.MainSequence
foreach ($s in $targets) {
    $e = $seq.AddEffect($s, 2, 3, 0)  # Fade, AfterPrev
    $e.Timing.Duration = [double]0.15
    $e.Timing.TriggerDelayTime = [double]0.05
    Write-Host "  Added to $($s.Name): Dur=$($e.Timing.Duration)s  Delay=$($e.Timing.TriggerDelayTime)s"
}

Write-Host "`n=== STEP E: Add 后立即读 MainSequence ==="
$seq = $slide.TimeLine.MainSequence
foreach ($eff in @($seq)) {
    $et = if($EFF_NAMES.ContainsKey($eff.EffectType)){$EFF_NAMES[$eff.EffectType]}else{$eff.EffectType}
    Write-Host "  $($eff.Shape.Name)  Dur=$($eff.Timing.Duration)s  Delay=$($eff.Timing.TriggerDelayTime)s  Type=$et"
}

$pres2.Close(); $pp2.Quit()
