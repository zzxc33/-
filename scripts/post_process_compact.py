# -*- coding: utf-8 -*-
"""快速给 8 页版 PPT 加切换效果 + 原生动画"""
import sys, zipfile, shutil, os, re, glob
sys.path.insert(0, r'd:\代码项目\毕业设计\scripts\libs')
from lxml import etree

pptx_path = r'd:\代码项目\毕业设计\defense\开题答辩_8页_2026.pptx'
TMPDIR = r'd:\代码项目\毕业设计\scripts\_pptx_tmp'

# --- XML 切换 ---
print("=== 加切换效果 ===")
if os.path.exists(TMPDIR): shutil.rmtree(TMPDIR)
os.makedirs(TMPDIR)
with zipfile.ZipFile(pptx_path, 'r') as zf: zf.extractall(TMPDIR)

transitions = [
    ('p:fade',       {}),            # 封面 fade
    ('p:push',       {'dir': 'r'}),  # 模块1 push right
    ('p:wipe',       {'dir': 'l'}),  # 模块2 wipe left
    ('p:split',      {'orient': 'horz', 'dir': 'out'}),  # 模块3a
    ('p:push',       {'dir': 'r'}),  # 模块3b
    ('p:reveal',     {'dir': 'r'}),  # 模块4
    ('p:blinds',     {'orient': 'horz'}),  # 模块5
    ('p:fade',       {}),            # 致谢 fade
]

slide_xmls = sorted(glob.glob(os.path.join(TMPDIR, 'ppt', 'slides', 'slide*.xml')),
                    key=lambda x: int(re.search(r'slide(\d+)\.xml', x).group(1)))

PPT_NS = {'p': 'http://schemas.openxmlformats.org/presentationml/2006/main'}
for idx, xml in enumerate(slide_xmls):
    tag, attrs = transitions[idx]
    tree = etree.parse(xml); root = tree.getroot()
    for old in root.findall('{http://schemas.openxmlformats.org/presentationml/2006/main}transition'):
        root.remove(old)
    trans = etree.SubElement(root, '{http://schemas.openxmlformats.org/presentationml/2006/main}transition')
    trans.set('advClick', '1')
    trans.set('spd', 'med' if tag not in ['p:fade'] else ('slow' if idx in [0,7] else 'fast'))
    # tag 形如 "p:fade" → 转为 Clark notation
    pfx, local = tag.split(':')
    full_tag = f'{{{PPT_NS[pfx]}}}{local}' if pfx in PPT_NS else f'{{http://schemas.openxmlformats.org/presentationml/2006/main}}{local}'
    typ = etree.SubElement(trans, full_tag)
    for k, v in attrs.items(): typ.set(k, v)
    tree.write(xml, xml_declaration=True, encoding='UTF-8', standalone=True)

out_zip = pptx_path + '.new'
if os.path.exists(out_zip): os.remove(out_zip)
with zipfile.ZipFile(out_zip, 'w', zipfile.ZIP_DEFLATED) as zf:
    for folder_name, _, filenames in os.walk(TMPDIR):
        for fn in filenames:
            fp = os.path.join(folder_name, fn)
            zf.write(fp, os.path.relpath(fp, TMPDIR))
shutil.move(out_zip, pptx_path); shutil.rmtree(TMPDIR)
print("  ✅ 切换效果已写入")

# --- COM 原生动画（极简快速版）---
print("\n=== 加原生动画 ===")
Get-Process_PowerShell()
import subprocess
# 调用 PowerShell COM 脚本
ps_code = '''
$EFF_FADE=2; $EFF_FLY=4; $EFF_EXPAND=33; $EFF_WIPE=12; $EFF_ZOOM=61; $EFF_DISSOLVE=55; $TRIG=3
$path = "''' + pptx_path.replace('\\','\\\\') + '''"

Get-Process POWERPNT -ErrorAction SilentlyContinue | Stop-Process -Force
Start-Sleep -Milliseconds 500
$pp = New-Object -ComObject PowerPoint.Application
$pp.Visible = -1
$pres = $pp.Presentations.Open($path, $false, $false, $false)

function Clear-Slide($s) { try { $q=$s.TimeLine.MainSequence; while($q.Count -gt 0){try{$q.Item(1).Delete()}catch{break}} } catch {} }
function Add-Ent($sh, $e, $d, $dur, $delay) {
    try {
        $seq = $sh.Parent.TimeLine.MainSequence
        $eff = $seq.AddEffect($sh, $e, $TRIG, 0)
        if($d -ne 0){ try { $eff.EffectParameters.Direction = $d } catch {} }
        $eff.Timing.Duration = [double]$dur
        $eff.Timing.TriggerDelayTime = [double]$delay
        # 清同一 slide 上的幽灵 Dur>0.5s 动画
    } catch {}
}

# 逐页清空 + 重新添加
for ($i=1; $i -le $pres.Slides.Count; $i++) {
    $slide = $pres.Slides.Item($i)
    Clear-Slide $slide
    $shapes = @($slide.Shapes | Where-Object {
        try { $t=$_.TextFrame.TextRange.Text; $t -and $t.Length -gt 3 } catch { $false }
    } | Sort-Object Top)
    
    $effs = @($EFF_FADE,$EFF_FLY,$EFF_WIPE,$EFF_EXPAND,$EFF_FLY,$EFF_ZOOM,$EFF_DISSOLVE,$EFF_FADE)
    $durs = @(0.18,0.15,0.12,0.18,0.15,0.15,0.12,0.22)
    $dirs = @(0,3,1,0,3,9,0,0)
    
    $j=0
    foreach($s in $shapes){
        $j++
        Add-Ent $s $effs[$i-1] $dirs[$i-1] $durs[$i-1] (($j-1)*0.04)
    }
    
    # 清幽灵 Dur>0.5s
    try {
        $seq = $slide.TimeLine.MainSequence
        for($k=$seq.Count; $k -ge 1; $k--){
            try { if($seq.Item($k).Timing.Duration -gt 0.5){ $seq.Item($k).Delete() } } catch {}
        }
    } catch {}
    Write-Host "  [$i] $($shapes.Count) shapes OK"
}

$pres.Save(); $pres.Close(); $pp.Quit()
[System.Runtime.Interopservices.Marshal]::ReleaseComObject($pres)|Out-Null
[System.Runtime.Interopservices.Marshal]::ReleaseComObject($pp)|Out-Null
[GC]::Collect(); [GC]::WaitForPendingFinalizers()
Write-Host "✅ 动画完成"
'''

# 写临时 ps1
ps1_path = r'd:\代码项目\毕业设计\scripts\_fast_anim.ps1'
with open(ps1_path, 'w', encoding='utf-8') as f: f.write(ps_code)

import subprocess
result = subprocess.run(
    ['powershell', '-ExecutionPolicy', 'Bypass', '-File', ps1_path],
    capture_output=True, text=True, timeout=300
)
print(result.stdout[-2000:])
if result.stderr: print("ERR:", result.stderr[-500:])
os.remove(ps1_path)
print("\n✅ 全部完成")
