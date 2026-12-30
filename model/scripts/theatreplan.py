"""逐路、逐层回读游戏格网。平面只作阅读辅助，碰撞仍由成品脚格复核。"""
from cloudchair import *
import math,base64
def typ(i):
    k=NAME[i]
    if not k or k in ('air','light','cave_air','void_air','barrier','structure_void','chain','torch','lantern','soul_lantern','soul_torch','wall_torch','end_rod')or k.endswith(('_carpet','_sign','_banner','_button','_pressure_plate')):return 0
    if k=='water':return 1
    if k=='grass_block' or 'leaves'in k or 'vine'in k or 'grass'in k or 'bush'in k:return 2
    if k.endswith('_door')or k.endswith('_gate'):return 3
    if k.endswith('_stairs')or k in ('ladder','scaffolding'):return 4
    if k.endswith(('_wall','_fence','_pane','_trapdoor','_slab')) or 'glass'in k or k=='iron_bars':return 5
    if k.endswith(('_log','_wood','_stem','_hyphae')):return 6
    if k.endswith(('_planks','_wart_block','_wool')) or 'terracotta' in k:return 7
    if k in ('dirt','stone','gravel','deepslate','sand'):return 8
    return 9
def plan(src,tag):
    typemap=np.array([typ(i)for i in range(len(NAME))],np.uint8)
    walks=json.loads((audit/'walk-all.json').read_text('utf8'))
    stops=json.loads((work/'stops-zip.json').read_text('utf8'))
    data={}
    for num,key in stops['walks']:
        check()
        pts=walks[num-1]['paths'][0]
        arr=np.asarray(pts)
        xmin,hmin,zmin=map(math.floor,arr.min(axis=0))
        xmax,hmax,zmax=map(math.floor,arr.max(axis=0))
        a=xmin-27;b=zmin-13;A=xmax+28;B=zmax+14
        volume=Volume(a,hmin-3,b,A,hmax+3,B,src,tag)
        shade=typemap[volume.grid];levels={};digests={}
        heights=sorted(set(math.floor(p[1])for p in pts))
        for h in heights:
            d=h-hmin+3
            k=shade[:,d+1,:]
            step=shade[:,d,:]
            under=shade[:,d-1,:]
            layer=np.where(k>0,k,np.where(step>0,10+step,np.where(under>0,20+under,np.where(shade[:,d-2,:],30,31)))).astype('u1')
            raw=layer.tobytes()
            levels[h]=base64.b64encode(raw).decode('ascii')
            digests[h]=sha(raw)
        data[num]=dict(source=volume.report(),shades=digests,levels=levels)
        print(num,key,len(heights),volume.chunks,flush=True)
    save(work/'flooring.json',data)
    save(work/'plans.json',{k:dict(source=v['source'],shades=v['shades'])for k,v in data.items()})
    print('PASS Theatre plans',len(data),sum(len(r['levels'])for r in data.values()),sum(t['source']['cells']for t in data.values()))
if __name__=='__main__':plan(*sys.argv[1:])
