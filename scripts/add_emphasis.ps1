# 给重点 shape 加强调动画（Emphasis）
# EffectType 枚举:
#   msoAnimEffectChangeFillColor    21
#   msoAnimEffectChangeFontSize     22
#   msoAnimEffectChangeFontColor    23
#   msoAnimEffectBoldFlash          24
#   msoAnimEffectReveal              -
#   msoAnimEffectBounce             47
#   msoAnimEffectSpin               48
#   msoAnimEffectSpiral             49
#   msoAnimEffectSquare             50
#   msoAnimEffectCompress           45
#   msoAnimEffectExpand             33
#   msoAnimEffectPulse              54  - 用 Trigger 点一下才出现

# 触发方式：我们用 AfterPrev，让强调动画紧跟入场动画之后自动播放

$EFF_EMPHASIS_PULSE    = 54   # Pulse
$EFF_EMPHASIS_BOUNCE   = 47   # Bounce  
$EFF_EMPHASIS_SPIN     = 48   # Spin
$EFF_EMPHASIS_GLOW     = 112  # Glow
$EFF_EMPHASIS_FLASH    = 75   # Flash
$TRIGGER_AFTER = 3

$pptxPath = "d:\代码项目\毕业设计\defense\开题答辩_2026.pptx"

Get-Process POWERPNT -ErrorAction SilentlyContinue | Stop-Process -Force
Start-Sleep -Milliseconds 800

$pp = New-Object -ComObject PowerPoint.Application
$pp.Visible = -1
$pres = $pp.Presentations.Open($pptxPath, $false, $false, $false)

$added = 0

function Add-Emphasis($shape, $eff, $dur, $delay) {
    $seq = $shape.Parent.TimeLine.MainSequence
    # Emphasis 用 msoAnimTriggerWithPrevious 或 AfterPrevious
    $e = $seq.AddEffect($shape, $eff, $TRIGGER_AFTER, 0)
    $e.Timing.Duration = [double]$dur
    $e.Timing.TriggerDelayTime = [double]$delay
    return $e
}

function Text-Contains($shape, $sub) {
    try {
        return $shape.TextFrame.TextRange.Text -match $sub
    } catch { return $false }
}

function Shape-IsCard($shape) {
    # 大矩形（宽高都 > 200）通常是卡片
    try {
        return ($shape.Width -gt 200 -and $shape.Height -gt 150 -and $shape.Type -eq 1)
    } catch { return $false }
}

function Shape-IsBigNumber($shape) {
    # 只有大数字文本框 (stat 卡片)
    try {
        $t = $shape.TextFrame.TextRange.Text.Trim()
        if (-not $t) { return $false }
        return ($t -match '^\d' -and $shape.Width -lt 180 -and $shape.Height -lt 80)
    } catch { return $false }
}

# ============ Slide 1: 封面 ============
$slide = $pres.Slides.Item(1)
foreach ($sh in @($slide.Shapes)) {
    if (Text-Contains $sh '音乐资源推荐与歌单管理系统') {
        Add-Emphasis $sh $EFF_EMPHASIS_GLOW 1.0 0.3 | Out-Null; $added++
        Write-Host "  [1] 主标题 Glow"
    }
    if (Text-Contains $sh '基于协同过滤') {
        Add-Emphasis $sh $EFF_EMPHASIS_FLASH 0.6 0.4 | Out-Null; $added++
        Write-Host "  [1] 副标题 Flash"
    }
}

# ============ Slide 2: 目录 ============
# 让每个目录卡片入场后 Bounce 一下
$slide = $pres.Slides.Item(2)
foreach ($sh in @($slide.Shapes)) {
    try {
        $t = $sh.TextFrame.TextRange.Text
        if ($t -match '^\d{2}' -and $sh.Height -lt 80 -and $sh.Height -gt 40) {
            Add-Emphasis $sh $EFF_EMPHASIS_BOUNCE 0.5 0.05 | Out-Null; $added++
        }
    } catch {}
}
Write-Host "  [2] 目录卡片 Bounce"

# ============ Slide 3: 背景 ============
# 让 stat 大数字 Pulse
$slide = $pres.Slides.Item(3)
foreach ($sh in @($slide.Shapes)) {
    $t = try { $sh.TextFrame.TextRange.Text.Trim() } catch { '' }
    if ($t -match '^\d') {
        Add-Emphasis $sh $EFF_EMPHASIS_PULSE 0.6 0.3 | Out-Null; $added++
    }
}
Write-Host "  [3] stat 数字 Pulse"

# ============ Slide 4: 研究意义 ============
$slide = $pres.Slides.Item(4)
foreach ($sh in @($slide.Shapes)) {
    $t = try { $sh.TextFrame.TextRange.Text } catch { '' }
    if ($t -match '理论意义|实践意义|工业价值|工程完整') {
        Add-Emphasis $sh $EFF_EMPHASIS_SPIN 0.45 0.1 | Out-Null; $added++
    }
}
Write-Host "  [4] 卡片标题 Spin"

# ============ Slide 7: 研究目标 ============
$slide = $pres.Slides.Item(7)
foreach ($sh in @($slide.Shapes)) {
    $t = try { $sh.TextFrame.TextRange.Text } catch { '' }
    if ($t -match '^[①⑥]') {
        Add-Emphasis $sh $EFF_EMPHASIS_GLOW 0.6 0.15 | Out-Null; $added++
    }
}
Write-Host "  [7] 目标编号 Glow"

# ============ Slide 9: 亮点 ============
$slide = $pres.Slides.Item(9)
foreach ($sh in @($slide.Shapes)) {
    $t = try { $sh.TextFrame.TextRange.Text } catch { '' }
    if ($t -match '双端架构|混合推荐引擎') {
        Add-Emphasis $sh $EFF_EMPHASIS_FLASH 0.7 0.3 | Out-Null; $added++
    }
}
Write-Host "  [9] 亮点标题 Flash"

# ============ Slide 12: 预期成果 ============
$slide = $pres.Slides.Item(12)
foreach ($sh in @($slide.Shapes)) {
    $t = try { $sh.TextFrame.TextRange.Text.Trim() } catch { '' }
    if ($t -match '^0[123]$') {
        Add-Emphasis $sh $EFF_EMPHASIS_SPIN 0.5 0.2 | Out-Null; $added++
    }
}
Write-Host "  [12] 成果编号 Spin"

$pres.Save(); $pres.Close(); $pp.Quit()
[System.Runtime.Interopservices.Marshal]::ReleaseComObject($pres)|Out-Null
[System.Runtime.Interopservices.Marshal]::ReleaseComObject($pp)|Out-Null
[GC]::Collect(); [GC]::WaitForPendingFinalizers()

Write-Host "`n✅ 强调动画已添加: $added 个" -ForegroundColor Green
