# 把封面主标题的 Glow 换成更柔和的 Pulse
$EFF_EMPHASIS_PULSE = 54
$EFF_EMPHASIS_FLASH = 75
$EFF_EMPHASIS_GLOW = 112
$EFF_EMPHASIS_NONE = 0
$TRIGGER_AFTER = 3

$pptxPath = "d:\代码项目\毕业设计\defense\开题答辩_2026.pptx"

Get-Process POWERPNT -ErrorAction SilentlyContinue | Stop-Process -Force
Start-Sleep -Milliseconds 800

$pp = New-Object -ComObject PowerPoint.Application
$pp.Visible = -1
$pres = $pp.Presentations.Open($pptxPath, $false, $false, $false)

# === 封面 ===
$slide = $pres.Slides.Item(1)
foreach ($sh in @($slide.Shapes)) {
    $t = try { $sh.TextFrame.TextRange.Text } catch { '' }
    
    if ($t -match '音乐资源推荐与歌单管理系统') {
        # 先清掉它的所有 Emphasis（保留 Entrance）
        $seq = $slide.TimeLine.MainSequence
        $toDel = @()
        foreach ($eff in @($seq)) {
            if ($eff.Shape -eq $sh -and $eff.EffectType -eq $EFF_EMPHASIS_GLOW) {
                $toDel += $eff
            }
        }
        foreach ($e in $toDel) { try { $e.Delete() } catch {} }
        Write-Host "  删除 Glow: $($toDel.Count) 个"
        
        # 换成柔和的 Pulse（幅度小，持续 1.2s 让它更缓）
        $e = $seq.AddEffect($sh, $EFF_EMPHASIS_PULSE, $TRIGGER_AFTER, 0)
        $e.Timing.Duration = [double]1.2
        $e.Timing.TriggerDelayTime = [double]0.35
        Write-Host "  已改为 Pulse, Dur=1.2s Delay=0.35s（柔和版）"
    }
    
    # 副标题 Flash 也柔和一点
    if ($t -match '基于协同过滤') {
        $seq = $slide.TimeLine.MainSequence
        $toDel = @()
        foreach ($eff in @($seq)) {
            if ($eff.Shape -eq $sh -and $eff.EffectType -eq $EFF_EMPHASIS_FLASH) {
                $toDel += $eff
            }
        }
        foreach ($e in $toDel) { try { $e.Delete() } catch {} }
        
        $e = $seq.AddEffect($sh, $EFF_EMPHASIS_PULSE, $TRIGGER_AFTER, 0)
        $e.Timing.Duration = [double]0.9
        $e.Timing.TriggerDelayTime = [double]0.4
        Write-Host "  副标题改为 Pulse 柔和版"
    }
}

$pres.Save(); $pres.Close(); $pp.Quit()
[System.Runtime.Interopservices.Marshal]::ReleaseComObject($pres)|Out-Null
[System.Runtime.Interopservices.Marshal]::ReleaseComObject($pp)|Out-Null
[GC]::Collect(); [GC]::WaitForPendingFinalizers()
Write-Host "✅ 完成" -ForegroundColor Green
