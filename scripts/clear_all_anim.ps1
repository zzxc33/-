# 彻底清空 - 用另一种方式
$pptxPath = "d:\代码项目\毕业设计\defense\开题答辩_2026.pptx"

# 先确保没有残留的 PowerPoint 进程
Get-Process POWERPNT -ErrorAction SilentlyContinue | Stop-Process -Force
Start-Sleep -Milliseconds 800

$pp = New-Object -ComObject PowerPoint.Application
$pp.Visible = -1
$pres = $pp.Presentations.Open($pptxPath, $false, $false, $false)

# 逐页清空所有 Timeline
for ($i=1; $i -le $pres.Slides.Count; $i++) {
    $slide = $pres.Slides.Item($i)
    try {
        $tl = $slide.TimeLine
        # 方法 1: 删 MainSequence
        try {
            $seq = $tl.MainSequence
            while ($seq.Count -gt 0) {
                try { $seq.Item(1).Delete() } catch { break }
            }
        } catch {}
        
        # 方法 2: 遍历所有 shapes 清各自的
        try {
            foreach ($sh in $slide.Shapes) {
                try {
                    $sseq = $sh.TimeLine.MainSequence
                    while ($sseq.Count -gt 0) {
                        try { $sseq.Item(1).Delete() } catch { break }
                    }
                } catch {}
            }
        } catch {}

        # 方法 3: 用 SelectAll + Delete（PowerPoint VBA 的方法）
        try {
            # 这招是 PowerPoint 自带的"删除所有动画"
            $slide.TimeLine.MainSequence.SelectAll()
            $slide.TimeLine.MainSequence.Delete()
        } catch {
            # 不支持就忽略
        }

        # 方法 4: 直接遍历所有 shape 重新清空
        $tryAgain = 0
        do {
            $still = 0
            try {
                foreach ($sh in $slide.Shapes) {
                    try {
                        foreach ($eff in @($sh.TimeLine.MainSequence)) {
                            try { $eff.Delete() } catch {}
                        }
                        if ($sh.TimeLine.MainSequence.Count -gt 0) { $still++ }
                    } catch {}
                }
            } catch {}
            $tryAgain++
        } while ($still -gt 0 -and $tryAgain -lt 5)
        
        # 验证
        $cnt = 0
        try { $cnt = $slide.TimeLine.MainSequence.Count } catch {}
        Write-Host "[$i] Clear done, remaining=$cnt"
    } catch {
        Write-Host "[$i] Clear FAIL: $_"
    }
}

$pres.Save()
$pres.Close()
$pp.Quit()

# 清理
[System.Runtime.Interopservices.Marshal]::ReleaseComObject($pres)|Out-Null
[System.Runtime.Interopservices.Marshal]::ReleaseComObject($pp)|Out-Null
[GC]::Collect(); [GC]::WaitForPendingFinalizers()

Write-Host "✅ 清空完成"
