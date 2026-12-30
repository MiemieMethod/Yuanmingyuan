"""两岸桥路现场图。按实装的区块取景，输出导览页面照片及机位表。"""
import json,sys
from stage import CACHE
from walkroute import guard,AUDIT
from view import render
from pathlib import Path
from PIL import Image, ImageDraw
cameras={"160":[1115,68.4,2034,1114,68.9,2052,78],"243":[702,156,1673,786,70,1570,60],"856":[2946,114,3369,2957,69,3388,78],"873":[2927,89,500,2899,71,489,62],"906":[3276,110,3060,3311,78,3120,61],"907":[3206,88,3105,3186,69,3081,65],"908":[1390,100,2115,1353,71,2070,65],"909":[315,86,2548,340,68,2510,58],"910":[1093,82,2025,1112,69,2050,55],"911":[2505,97,240,2548,69,236,68],"912":[4842,91,2146,4874,69,2128,63],"913":[4200,125,444,4205,73,514,70],"914":[2075,91,2574,2057,69,2546,69],"915":[1055,88,2493,1088,72,2513,69],"916":[1891,95,1202,1855,70,1216,66],"917":[1116,88,458,1087,70,479,61],"918":[3002,103,781,3053,71,790,61],"919":[3850,94,1752,3817,70,1723,60],"920":[3547,87,430,3573,70,404,61],"921":[1840,107,1009,1875,75,951,61],"922":[2927,91,547,2889,71,506,56],"923":[3173,92,1188,3214,72,1217,65],"924":[3955,112,578,4010,76,631,66]}
pilot="--pilot" in sys.argv
wanted={int(i) for i in sys.argv[1:]if i.isdecimal()}
out=AUDIT/'两岸桥路'
out.mkdir(exist_ok=True)
w,h,ss=(320,180,1)if pilot else (1280,720,2)
stem='校样'if pilot else'实景'
board=Image.new('RGB',(320*4,201*((len(cameras)+3)//4)),(242,238,227))
for j,(n,cam)in enumerate(cameras.items()):
    guard()
    f=out/(stem+n+'.webp')
    if int(n)in wanted or not wanted and not f.exists():
        render(f,tuple(cam[:3]),tuple(cam[3:6]),w,h,ss=ss,threads=7,fov=cam[-1],radius=545,folder=CACHE/'lettergrid')
        print(n,w,h,flush=True)
    if f.exists():
        with Image.open(f)as im:
            assert im.size==(w,h)
            board.paste(im.resize((320,180)),(j%4*320,j//4*201))
        ImageDraw.Draw(board).text((j%4*320+12,j//4*201+182),n,fill=(22,35,49))
board.save(out/(stem+'.jpg'),quality=92)
if not pilot:(out/'机位.json').write_text(json.dumps(cameras,ensure_ascii=False,indent=1),'utf8')
