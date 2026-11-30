$EFF_FADE=2; $EFF_FLY=4; $EFF_EXPAND=33; $EFF_WIPE=12; $EFF_ZOOM=61; $EFF_DISSOLVE=55; $TRIG=3

$path = "d:\代码项目\毕业设计\defense\开题答辩_8页_2026.pptx"

Get-Process POWERPNT -ErrorAction SilentlyContinue | Stop-Process -Force
Start-Sleep -Milliseconds 500

$pp = New-Object -ComObject PowerPoint.Application
$pp.Visible = -1
$pres = $pp.Presentations.Open($path, $false, $false, $false)

function Clear-Slide($s) {
    try {
        $q = $s.TimeLine.MainSequence
        while ($q.Count -gt 0) { try { $q.Item(1).Delete() } catch { break } }
    } catch {}
}

function Add-Ent($sh, $e, $d, $dur, $delay) {
    try {
        $seq = $sh.Parent.TimeLine.MainSequence
        $eff = $seq.AddEffect($sh, $e, $TRIG, 0)
        if ($d -ne 0) { try { $eff.EffectParameters.Direction = $d } catch {} }
        $eff.Timing.Duration = [double]$dur
        $eff.Timing.TriggerDelayTime = [double]$delay
    } catch {}
}

# 逐页清空 + 重新添加动画
$effs = @($EFF_FADE,$EFF_FLY,$EFF_WIPE,$EFF_EXPAND,$EFF_FLY,$EFF_ZOOM,$EFF_DISSOLVE,$EFF_FADE)
$durs = @(0.18,0.15,0.12,0.18,0.15,0.15,0.12,0.22)
$dirs = @(0,3,1,0,3,9,0,0)

for ($i=1; $i -le $pres.Slides.Count; $i++) {
    $slide = $pres.Slides.Item($i)
    Clear-Slide $slide
    
    $shapes = @($slide.Shapes | Where-Object {
        try { $t=$_.TextFrame.TextRange.Text; $t -and $t.Length -gt 3 } catch { $false }
    } | Sort-Object Top)
    
    $j = 0
    foreach ($s in $shapes) {
        $j++
        Add-Ent $s $effs[$i-1] $dirs[$i-1] $durs[$i-1] (($j-1)*0.04)
    }
    
    # 清幽灵 Dur>0.5s
    try {
        $seq = $slide.TimeLine.MainSequence
        for ($k=$seq.Count; $k -ge 1; $k--) {
            try { if ($seq.Item($k).Timing.Duration -gt 0.5) { $seq.Item($k).Delete() } } catch {}
        }
    } catch {}
    Write-Host "  [$i] $($shapes.Count) shapes OK"
}

$pres.Save()
$pres.Close()
$pp.Quit()
[System.Runtime.Interopservices.Marshal]::ReleaseComObject($pres)|Out-Null
[System.Runtime.Interopservices.Marshal]::ReleaseComObject($pp)|Out-Null
[GC]::Collect(); [GC]::WaitForPendingFinalizers()
Write-Host "✅ 原生动画完成" -ForegroundColor Green
