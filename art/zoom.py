import sys
from PIL import Image
sh=Image.open('out/bear.png'); W=48
picks=[(int(a),int(b)) for a,b in (x.split(',') for x in sys.argv[1:])]
out=Image.new('RGBA',(W*len(picks),W),(255,255,255,255))
for i,(r,c) in enumerate(picks):
    out.alpha_composite(sh.crop((c*W,r*W,c*W+W,r*W+W)),(i*W,0))
out.resize((out.width*10,out.height*10),Image.NEAREST).save('out/zoom.png')
