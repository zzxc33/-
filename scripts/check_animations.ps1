# 核验 PPT 里的实际动画
$EFF_NAMES = @{
    2='Fade'; 4='Fly'; 6='Split'; 12='Wipe'; 33='Expand'; 34='Diamond'
    35='Wheel'; 41='Random'; 51='Peek'; 53='Push'; 55='Dissolve'; 61='Zoom'; 71='Bounce'
}
$DIR_NAMES = @{
    0='None'; 1='Left'; 2='Up'; 3='Down'; 4='Right'
    5='UpLeft'; 6='UpRight'; 7='DownLeft'; 8='DownRight'
    9='In'; 10='Out'; 11='InCircle'; 12='OutCircle'
}
$TRIG_NAMES = @{ 1='Click'; 2='WithPrev'; 3='AfterPrev' }

$pptxPath = "d:\代码项目\毕业设计\defense\开题答辩_2026.pptx"
$pp = New-Object -ComObject PowerPoint.Application
$pp.Visible = -1
$pres = $pp.Presentations.Open($pptxPath, $false, $true, $false)  # 只读打开

$report = @()
$totalShapes = 0
$totalAnims = 0
$totalOk = 0
$totalFail = 0

for ($i = 1; $i -le $pres.Slides.Count; $i++) {
    $slide = $pres.Slides.Item($i)
    $slideName = $slide.Name
    $shapes = @($slide.Shapes)
    $totalShapes += $shapes.Count

    # 收集动画序列
    $seq = $null
    try { $seq = $slide.TimeLine.MainSequence } catch {}
    $animCount = if ($seq) { $seq.Count } else { 0 }
    $totalAnims += $animCount

    # 核验
    $noAnimCount = $shapes.Count - $animCount  # 可能包含 chrome + 无法动画的 shape

    # 每页动画类型分布
    $effects = @{}
    $durations = @()
    $delays = @()
    foreach ($eff in @($seq)) {
        try {
            $et = $eff.EffectType
            $dur = [math]::Round($eff.Timing.Duration, 3)
            $delay = [math]::Round($eff.Timing.TriggerDelayTime / 1000.0, 3)
            if (-not $effects.ContainsKey($et)) { $effects[$et] = 0 }
            $effects[$et]++
            $durations += $dur
            $delays += $delay
            $totalOk++
        } catch { $totalFail++ }
    }

    $effectsStr = ($effects.Keys | ForEach-Object {
        $name = if ($EFF_NAMES.ContainsKey($_)) { $EFF_NAMES[$_] } else { "Type$_" }
        "${name}×$($effects[$_])"
    }) -join ', '

    $minDur = if ($durations) { ($durations | Measure-Object -Minimum).Minimum } else { 0 }
    $maxDur = if ($durations) { ($durations | Measure-Object -Maximum).Maximum } else { 0 }
    $totalTime = if ($delays -and $durations) { [math]::Round((($delays | Measure-Object -Maximum).Maximum) + ($durations | Measure-Object -Maximum).Maximum, 3) } else { 0 }

    $line = @"
[Page $i] $slideName
  Shapes : $($shapes.Count)  |  Animated : $animCount  |  No-anim : $noAnimCount
  Effect : $effectsStr
  Dur    : ${minDur}s ~ ${maxDur}s
  Delay  : 0s ~ $(($delays | Measure-Object -Maximum).Maximum)s
  Total  : ~${totalTime}s (first to last fully visible)
"@
    $report += $line
    Write-Host $line
}

Write-Host @"
========================================
SUMMARY
  Slides      : $($pres.Slides.Count)
  Total shapes: $totalShapes
  Animations  : $totalAnims  (OK: $totalOk, Fail: $totalFail)
  Coverage    : $([math]::Round($totalAnims / $totalShapes * 100, 1))%
========================================
"@ -ForegroundColor Cyan

$pres.Close()
$pp.Quit()
[System.Runtime.Interopservices.Marshal]::ReleaseComObject($pres)|Out-Null
[System.Runtime.Interopservices.Marshal]::ReleaseComObject($pp)|Out-Null
[GC]::Collect(); [GC]::WaitForPendingFinalizers()
