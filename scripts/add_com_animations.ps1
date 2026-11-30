# 最终版：AddEffect 后清同一 shape 上的冗余动画
$EFF_FADE=2; $EFF_FLY=4; $EFF_SPLIT=6; $EFF_WIPE=12; $EFF_EXPAND=33
$EFF_DIAMOND=34; $EFF_WHEEL=35; $EFF_RANDOM=41; $EFF_PEEK=51; $EFF_PUSH=53
$EFF_DISSOLVE=55; $EFF_ZOOM=61; $EFF_BOUNCE=71
$DIR_NONE=0; $DIR_LEFT=1; $DIR_UP=2; $DIR_DOWN=3; $DIR_RIGHT=4
$DIR_UPLEFT=5; $DIR_UPRIGHT=6; $DIR_DOWNLEFT=7; $DIR_DOWNRIGHT=8
$DIR_IN=9; $DIR_OUT=10
$TRIGGER_AFTER=3

$pptxPath = "d:\代码项目\毕业设计\defense\开题答辩_2026.pptx"

# 彻底清空 + 保存 + 关闭（确保干净）
Write-Host "=== 清空旧动画 ===" -ForegroundColor Yellow
Get-Process POWERPNT -ErrorAction SilentlyContinue | Stop-Process -Force
Start-Sleep -Milliseconds 800

$pp = New-Object -ComObject PowerPoint.Application
$pp.Visible = -1
$pres = $pp.Presentations.Open($pptxPath, $false, $false, $false)

for ($i=1; $i -le $pres.Slides.Count; $i++) {
    $slide = $pres.Slides.Item($i)
    try { $seq = $slide.TimeLine.MainSequence; while($seq.Count -gt 0){try{$seq.Item(1).Delete()}catch{break}} } catch {}
    foreach ($sh in @($slide.Shapes)) {
        try { $sseq = $sh.TimeLine.MainSequence; while($sseq.Count -gt 0){try{$sseq.Item(1).Delete()}catch{break}} } catch {}
    }
    try { $seq = $slide.TimeLine.MainSequence; while($seq.Count -gt 0){try{$seq.Item(1).Delete()}catch{break}} } catch {}
}
$pres.Save(); $pres.Close(); $pp.Quit()
[System.Runtime.Interopservices.Marshal]::ReleaseComObject($pres)|Out-Null
[System.Runtime.Interopservices.Marshal]::ReleaseComObject($pp)|Out-Null
[GC]::Collect()
Get-Process POWERPNT -ErrorAction SilentlyContinue | Stop-Process -Force
Start-Sleep -Milliseconds 1500

# === 现在干净打开，添加动画 ===
Write-Host "`n=== 添加干净动画 ===" -ForegroundColor Yellow
$pp = New-Object -ComObject PowerPoint.Application
$pp.Visible = -1
$pres = $pp.Presentations.Open($pptxPath, $false, $false, $false)

# 记录我们加的 Effect 对象（用于最后清理冗余）
$allAddedEffects = @()

function Add-Entrance($shape, $eff, $dir, $durSec, $delaySec) {
    $seq = $shape.Parent.TimeLine.MainSequence
    
    # 加动画（会产生我们要的 + PowerPoint 自动附加的）
    $ourEffect = $seq.AddEffect($shape, $eff, $TRIGGER_AFTER, 0)
    if ($dir -ne 0) { try { $ourEffect.EffectParameters.Direction = $dir } catch {} }
    $ourEffect.Timing.Duration = [double]$durSec
    $ourEffect.Timing.TriggerDelayTime = [double]$delaySec
    
    # 立即清同一 shape 上的其他动画！
    # 因为 AddEffect 对某些 shape 类型（Rectangle）会自动附加 Dur=0.5s 的默认 Fade
    try {
        $sseq = $shape.TimeLine.MainSequence
        # 遍历并删除除我们自己加的 $ourEffect 之外的所有
        $toRemove = @()
        foreach ($e in @($sseq)) {
            if ($e -ne $ourEffect) { $toRemove += $e }
        }
        foreach ($e in $toRemove) {
            try { $e.Delete() } catch {}
        }
    } catch {}
    
    return $ourEffect
}

function Test-Chrome($shape) {
    try {
        $t=$shape.TextFrame.TextRange.Text
        if(-not $t){return $false}; if($t.Length -lt 3){return $true}
        if($t -match 'MUSIC.*RECOMMENDATION|OPENING DEFENSE|\d+\s*/\s*\d+|开题答辩'){return $true}
        return $false
    } catch { return $false }
}

$configs = @(
    @{e=$EFF_FADE;    d=$DIR_NONE;  dur=0.18; step=0.04},   # 封面
    @{e=$EFF_FLY;     d=$DIR_DOWN;  dur=0.15; step=0.04},   # 目录
    @{e=$EFF_FADE;    d=$DIR_NONE;  dur=0.15; step=0.035}, # 背景
    @{e=$EFF_EXPAND;  d=$DIR_NONE;  dur=0.18; step=0.04},   # 意义
    @{e=$EFF_WIPE;    d=$DIR_LEFT;  dur=0.12; step=0.035}, # 现状
    @{e=$EFF_ZOOM;    d=$DIR_IN;    dur=0.15; step=0.04},   # 内容
    @{e=$EFF_EXPAND;  d=$DIR_NONE;  dur=0.18; step=0.04},   # 目标
    @{e=$EFF_FLY;     d=$DIR_DOWN;  dur=0.15; step=0.04},   # 技术路线
    @{e=$EFF_FADE;    d=$DIR_NONE;  dur=0.15; step=0.04},   # 亮点
    @{e=$EFF_ZOOM;    d=$DIR_IN;    dur=0.15; step=0.04},   # 可行性
    @{e=$EFF_DISSOLVE;d=$DIR_NONE;  dur=0.12; step=0.035}, # 进度
    @{e=$EFF_EXPAND;  d=$DIR_NONE;  dur=0.18; step=0.04},   # 预期成果
    @{e=$EFF_FADE;    d=$DIR_NONE;  dur=0.25; step=0.06}   # 致谢
)

for ($i=1; $i -le $pres.Slides.Count; $i++) {
    $slide = $pres.Slides.Item($i)
    $c = $configs[$i-1]
    $targets = @($slide.Shapes | Where-Object { -not (Test-Chrome $_) } | Sort-Object Top)
    $j=0
    foreach($s in $targets){ 
        $j++
        Add-Entrance $s $c.e $c.d $c.dur (($j-1)*$c.step)
    }
    Write-Host "  [$i] $($targets.Count) shapes OK"
    
    # 关键：加完后清 slide 级 MainSequence 里的幽灵动画（Dur > 0.5s 的全删）
    try {
        $seq = $slide.TimeLine.MainSequence
        $tries = 0
        do {
            $removed = 0
            for ($k = $seq.Count; $k -ge 1; $k--) {
                try {
                    $eff = $seq.Item($k)
                    $dur = [math]::Round($eff.Timing.Duration, 3)
                    if ($dur -gt 0.5) {
                        $eff.Delete()
                        $removed++
                    }
                } catch { break }
            }
            $tries++
        } while ($removed -gt 0 -and $tries -lt 3)
    } catch {}
}

# === 核验 ===
Write-Host "`n=== 核验 ===" -ForegroundColor Yellow
$allClean = $true
$totalAnim = 0
for ($i=1; $i -le $pres.Slides.Count; $i++) {
    $slide = $pres.Slides.Item($i)
    $seq = $slide.TimeLine.MainSequence
    $durs = @()
    foreach ($eff in @($seq)) {
        $totalAnim++
        $durs += [math]::Round($eff.Timing.Duration, 3)
    }
    $minD = if($durs){($durs|Measure-Object -Minimum).Minimum}else{0}
    $maxD = if($durs){($durs|Measure-Object -Maximum).Maximum}else{0}
    Write-Host "  [$i] $($seq.Count) anims  Dur range: ${minD}~${maxD}s"
    if ($maxD -gt 0.5) { Write-Host "       ⚠ 残留旧动画" -ForegroundColor Red; $allClean = $false }
}

$pres.Save(); $pres.Close(); $pp.Quit()
[System.Runtime.Interopservices.Marshal]::ReleaseComObject($pres)|Out-Null
[System.Runtime.Interopservices.Marshal]::ReleaseComObject($pp)|Out-Null
[GC]::Collect(); [GC]::WaitForPendingFinalizers()

if ($allClean) { 
    Write-Host "`n✅ 全部干净！$totalAnim 个动画，Duration 全 ≤ 0.5s" -ForegroundColor Green 
} else { 
    Write-Host "`n❌ 仍有残留" -ForegroundColor Red 
}
