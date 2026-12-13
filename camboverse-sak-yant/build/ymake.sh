#!/bin/bash
# ymake.sh <nn> <pdf_page> <x0,y0,x1,y1> : trace one yantra and make its 3 GLBs + check pictures (all local, CPU)
set -e
S=/tmp/claude-0/-home-user/19a39da9-75be-5ce7-9e24-9382f07ce5d4/scratchpad; Y=$S/yant; N=$1; P=$2; BOX=$3
D=$Y/y$N; mkdir -p $D/glb; SRC=${IMG:-$Y/img/p$P-000.png}
PY=$S/cvenv/bin/python; BP=$S/bpyenv/bin/python; OBJ=$S/mpfb/mpfb/data/3dobjs/base.obj
$PY -I $Y/trace.py $SRC $BOX $D
$PY -I - <<PYEOF
from PIL import Image
box=[int(v) for v in "$BOX".split(",")]
a=Image.open('$D/yantra_lines.png').convert('RGB'); a=a.resize((900,int(900*a.height/a.width)))
b=Image.open('$SRC').crop(box).convert('RGB').resize(a.size)
c=Image.new('RGB',(1800,a.height),'white'); c.paste(b,(0,0)); c.paste(a,(900,0)); c.save('$D/cmp.jpg',quality=88)
PYEOF
cd $Y
LINES_ONLY=1 $BP -I yscene.py -- left glb $D/glb/yantra${N}_lines.glb 10 10 1 $D > /dev/null 2>&1
GLB_OUT=$D/glb/yantra${N}_tattoo_only.glb $BP -I ydemo.py -- solo 1 x 10 10 1 $D $OBJ > /dev/null 2>&1
GLB_OUT=$D/glb/yantra${N}_body.glb $BP -I ydemo.py -- body 1 x 10 10 1 $D $OBJ > /dev/null 2>&1
$BP -I glbview.py -- $D/glb/yantra${N}_lines.glb $D/glb/v_lines.png 0 > /dev/null 2>&1
$BP -I glbview.py -- $D/glb/yantra${N}_tattoo_only.glb $D/glb/v_tat.png 150 > /dev/null 2>&1
$BP -I glbview.py -- $D/glb/yantra${N}_body.glb $D/glb/v_body.png 160 > /dev/null 2>&1
$PY -I - <<PYEOF
from PIL import Image
c=Image.new('RGB',(2100,800))
for i,f in enumerate(['v_lines','v_tat','v_body']): c.paste(Image.open('$D/glb/'+f+'.png'),(700*i,0))
c.save('$D/glb/views.jpg',quality=88)
PYEOF
ls -la $D/glb/*.glb
