"""门前巡视与局部近照。相机可离地，游戏站点另表。"""
from lion import *
from view import render
import os
frames=[["pair",[1296.5,70.62,2713.5],[1296.5,73.65,2683],90,0],["portrait",[1304,71.54,2696],[1312.5,73.45,2689.5],45,0],["female",[1289,72.1,2695.8],[1280.5,73.42,2689.5],45,0],["near",[1301.10989679,72.46656057,2696.25737919],[1312.5,73.55,2689.5],45,0],["east",[1312.5,70.62,2696.5],[1312.5,73.37,2689.56],65,0],["west",[1280.5,70.62,2696.5],[1280.5,73.37,2689.56],65,0],["relic",[1301.5,70.62,2696.5],[1312.5,73.55,2689.5],46,0],["cub",[1283.02,72.92,2692.41],[1281.08,72.74,2690.67],41,0],["ball",[1310.7,72.88,2692.53],[1311.9,72.7,2690.68],46,0],["bell",[1311,73.68,2692.8],[1312.4,73.68,2690.5],46,0],["mat",[1308.5,71.72,2689.4],[1311.3,71.68,2689.5],80,0],["mane",[1314.5,74.5,2685.5],[1312.5,74.84,2689.45],52,0],["gate",[1296.5,70.62,2703.5],[1296.5,76.5,2681.5],97,0],["sky",[1343,99,2734],[1296.5,70,2686],66,0],["road",[1296.5,81,2736],[1296.5,71.1,2687],65,0],["door",[1304.5,72.62,2664],[1304.5,72.8,2685],83,0],["cross",[1316,70.62,2696],[1285,73,2680],89,0],["dusk",[1304,71.54,2696],[1312.5,73.45,2689.5],50,0.58],["head",[1310.63,74.36,2692.78],[1312.5,75.15,2690.13],48,0],["eyes",[1312.5,75.1,2693.7],[1312.5,75.1,2690.5],50,0],["hero",[1321.9,73,2700.9],[1300,73.3,2683.8],63,0],["review",[1296.5,74.3,2666.5],[1296.5,73.4,2692],88,0],["path",[1296.5,78,2711],[1296.5,74,2686],97,0],["both",[1324.5,75.6,2694.8],[1300,73.5,2686.7],44,0],["left",[1271.4,72.1,2698.8],[1290,73.54,2685.7],67,0],["archivox",[1304,71.54,2696],[1312.5,73.45,2689.5],45,0]]
if __name__=='__main__':
    small='--small'in sys.argv
    root=work/('quick' if small else 'scene');root.mkdir(exist_ok=True,parents=True)
    keys=[s for s in sys.argv[1:]if not s.startswith('--')]
    for key,eye,aim,fov,night in frames:
        if keys and key not in keys:continue
        check()
        detail=key!='archivox'
        os.environ['YMY_VIEW_DLL']='ray_copper47.dll'
        os.environ['YMY_LION']='1'if detail else '0'
        dest=root/(key+'.webp')
        radius=185 if key in ('road','sky','left','hero','door','review','cross','both','path','pair','gate')else 104
        sunshine=(.56,.81,.69)if key in ('female','west','cub','hero','eyes','both')else(.37,.94,-.51)if key in ('mane','review','door')else(-.62,.79,.74)
        ss=3 if key in ('cub','ball','head','eyes','mat','bell','near','mane')else 2
        render(dest,eye,aim,600 if small else 1620,400 if small else 1080,ss=1 if small else ss,fov=fov,
               sun=sunshine,radius=100 if small and CACHE.name=='stage470' else radius,threads=10,folder=CACHE/('lettergrid'if detail else'grid'),night=night)
        print(key,dest.stat().st_size,flush=True)
    save(work/('preview.json'if small else 'scenes.json'),frames)
    assert keys or len(list(root.glob('*.webp')))==len(frames)
    print('PASS Gate photos',len(frames))
