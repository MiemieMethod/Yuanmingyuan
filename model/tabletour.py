"""Sight lines to mounted calligraphy. Never overwrites a user's save."""
import os,sys,math,collections,functools,json,csv,io
from pathlib import Path
import numpy as np
from stage import ROOT,CACHE,W,L
from anvil import LOW,WORLD
from compose import check
from register import PAD,VACANT,SCREEN,walking,read_grid
from blockstates import NAME,PROP,mask
from tour import visible,text,file,jsonstr
from boards import AXES,read,dump,facepos,backing
n=CACHE.name.removeprefix('stage')
out=CACHE/'tablets'
audit=ROOT/'tmp'/('audit'+n)
world=ROOT/'tmp'/('edition'+n)/WORLD
def target(d):
    x,y,z=d['p']
    a,b,*_=AXES[d['side']]
    return np.array([x+.5-a*.458,y+.5,z+.5-b*.458])
def standing(d,A,maps):
    valid,height,group,wide,openair,served=maps
    x,y,z=d['p']
    a,b,*_=AXES[d['side']]
    w=d['tiles']
    pts=[]
    for r in range(1,32):
        for off in range(-min(r,13),min(r,13)+1):
            u=x+a*r+b*off
            v=z+b*r-a*off
            if not (0<=u<W and 0<=v<L):continue
            h=int(height[v,u])
            if valid[v,u] and wide[v,u]>=3 and h<=y:
                pts.append((u,h,v,r,off,0 if group[v,u] in served else 2))
    if not pts:return None
    return pickbest(d,A,pts)
CLEAR=VACANT|mask(lambda s:s in {'light','glass'} or s.endswith(('_wall_sign','_glass','_glass_pane','_torch','_button')))
def pickbest(d,A,pts):
    a,b,*_=AXES[d['side']]
    x,y,z=d['p'];width=d['tiles']
    edge=np.array([b,0,-a])
    tt=target(d)
    # Sample centre and both edges, then repeat at top and bottom.
    taps=np.array([tt+f*edge*width+[0,k,0] for k in [0,.38,-.38] for f in [0,-.43,.43,-.25,.25]])
    P=np.array(pts,dtype=np.int32)
    E=P[:,:3]+[.5,1.62,.5]
    dist=np.linalg.norm(E-tt,axis=1)
    r=P[:,3]+.45
    goal=max(width*1.55,4.6)
    cost=abs(dist-goal)*.68+np.maximum(goal*.74-dist,0)*2+abs(E[:,1]-tt[1])*6/r+abs(P[:,4])*9/r+P[:,5]
    ind=cost.argsort()
    best=None
    for j in range(0,len(P),24):
        check()
        cand=ind[j:j+24]
        if best is not None and cost[cand[0]]>=best[0]:break
        m=max(24,math.ceil(max(dist[cand])*6))
        eye=E[cand,None,None,:]
        q=np.floor(eye+(taps[None,:,None,:]-eye)*np.linspace(.01,1,m)[None,None,:,None]).astype('i4')
        trace=A[q[:,:,:,2],q[:,:,:,1]-LOW,q[:,:,:,0]]
        good= np.all(CLEAR[trace],axis=2)
        c=good.sum(axis=1)
        score=cost[cand]+(15-c)*2+(~good[:,0])*35
        i=np.argmin(score)
        if best is None or score[i]<best[0]:
            best=score[i],int(cand[i]),int(c[i]),bool(good[i,0])
    k=best[1]
    u,h,v=P[k,:3].tolist()
    assert PAD[A[v,h-LOW-1,u]] and VACANT[A[v,h-LOW:h+2-LOW,u]].all()
    dx,dy,dz=tt-E[k]
    yaw,pitch=math.degrees(math.atan2(-dx,dz)),-math.degrees(math.atan2(dy,math.hypot(dx,dz)))
    return dict(place=[u,h,v,round(yaw,2),round(pitch,2)],clear=best[2],centre=best[3],distance=round(float(dist[k]),2),base=NAME[A[v,h-LOW-1,u]])

def choose():
    plan=read(out/'tablets.json')
    A=read_grid(CACHE/'lettergrid')
    maps=walking(audit,A)
    views=[]
    for d in plan['tablets']:
        check()
        trial=standing(d,A,maps)
        views.append(dict(no=d['no'],text=d['text'],**(trial or {})))
    dump(out/'sight.json',views)
    print(collections.Counter(v.get('clear') for v in views))
    print([(v['no'],v['text'],v.get('clear'),v.get('place'))for v in views if v.get('clear',0)<15])
if __name__=='__main__'and sys.argv[1]=='choose':choose()

def extra(d,A):
    x,y,z=d['p'];a,b,*_=AXES[d['side']]
    candidates=[]
    for r in range(1,102):
        for off in range(-min(r*2,35),min(r*2,35)+1):
            u,v=x+a*r+b*off,z+b*r-a*off
            if not 1<u<W-2 or not 1<v<L-2:continue
            col=A[v,:,u]
            ok=PAD[col[:-2]] & VACANT[col[1:-1]] & VACANT[col[2:]]
            for h in np.nonzero(ok)[0]+LOW+1:
                if not 65<=h<min(y+1,84):continue
                idx=h-LOW
                level=A[v-1:v+2,idx-1:idx+2,u-1:u+2]
                sides=np.count_nonzero(PAD[level[:,0,:]]&VACANT[level[:,1,:]]&VACANT[level[:,2,:]])
                if sides<3:continue
                candidates.append((u,int(h),v,r,off,float(h>75)*7+(sides<5)*2))
    return pickbest(d,A,candidates)if candidates else None
def extended():
    plan=read(out/'tablets.json')
    A=read_grid(CACHE/'lettergrid')
    views=read(out/'sight.json')
    for d,row in zip(plan['tablets'],views):
        assert d['no']==row['no']
        if row.get('clear')==15:continue
        t=extra(d,A)
        print(d['no'],d['text'],row.get('clear'),t,flush=True)
        if t and t['centre'] and (t['clear']>row.get('clear',0) or not row.get('centre')):row.update(t)
    dump(out/'second.json',views)
if __name__=='__main__'and sys.argv[1]=='extend':extended()

def collect():
    import ctypes
    def simplify(s):
        b=ctypes.create_unicode_buffer(96)
        assert ctypes.windll.kernel32.LCMapStringW(0x0804,0x2000000,s,-1,b,96)
        return b.value
    plan=read(out/'tablets.json')
    primary=read(out/'sight.json')
    revised=read(out/'second.json')
    pts=read(world.parent/'visits.json')
    if (out/'opt.json').exists():
        for idx,r in enumerate(revised):
            opt=read(out/'opt.json').get(str(r['no']))
            if opt:revised[idx]=opt
    assert len(primary)==len(revised)==len(plan['tablets'])
    rows=[]
    for d,old,new in zip(plan['tablets'],primary,revised):
        assert d['no']==old['no']==new['no']
        if new.get('base')=='light_gray_concrete' and new['distance']<3:new=old
        assert new.get('place') and new['centre'],d
        xyz=d['p']
        near=min(pts,key=lambda p:math.hypot(xyz[0]-p['x'],xyz[2]-p['z']))
        u,h,v,yaw,pitch=new['place']
        remark=''
        if new['clear']<15:
            remark='檐柱或陈设遮住局部，整幅请见匾额图录。'
            if d['text'] in ('佳氣迎人','對溪山'):remark='在万方安和镜前看陈设。背面题额受镜座遮挡，整幅请见匾额图录。'
        if new['distance']>25:remark='隔水远眺。字形可在匾额图录中放大。'
        if d['text']=='正大光明':
            d['note']=d['note'].replace('外檐题字与御座上方匾额','正殿南外檐额' if xyz[2]>2420 else '正殿御座上方匾额')
        cn=simplify(d['text'])
        rows.append(dict(**d,simple=cn,near=near['no'],station=near['name'],view=new,remark=remark,
                         cmd=f"/function ymy:tablet/n{d['no']:03}",sideName={'north':'北','south':'南','west':'西','east':'东'}[d['side']]))
    return rows
def game():
    from ingame import pick,heading,verify_links
    from anvil import read_chunk,decode_chunk
    from math import ceil
    def key(d):return d['cmd'].split(':')[1]
    @functools.lru_cache(24)
    def grid(cx,cz):return decode_chunk(read_chunk(world,cx,cz))
    def block(x,y,z):return int(grid(x//16,z//16)[z%16,y+64,x%16])
    rows=collect()
    for d in rows:
        check()
        u,h,v,yaw,pitch=d['view']['place']
        assert PAD[block(u,h-1,v)] and all(VACANT[block(u,k,v)] for k in (h,h+1)),d
        assert NAME[block(u,h-1,v)]==d['view']['base']
    folder=world/'datapacks/three_gardens/data/ymy/functions'
    menu=folder/'menu.mcfunction'
    lines=menu.read_text('utf8').splitlines()
    if not any('/function ymy:tablet"' in s for s in lines):
        items=json.loads(lines[-1].split('tellraw @s ')[1])
        assert 'ymy:daguan' in lines[-1]
        lines[-1]='tellraw @s '+jsonstr(items+[pick('匾额','tablet','yellow')])
        file(menu,lines)
    assert menu.read_text('utf8').count('/function ymy:tablet"')==1
    def save(k,lines):check();file(folder/(k+'.mcfunction'),lines)
    focus=[d for d in rows if d['note'].startswith('资料')]
    assert 12<=len(focus)<=len(rows) and len({d['no']for d in focus})==len(focus)
    pages=[rows[i:i+10]for i in range(0,len(rows),10)]
    group=[pages[i:i+6]for i in range(0,len(pages),6)]
    selections=[focus[i:i+15]for i in range(0,len(focus),15)]
    def section(j):return 'tablet' if j%len(selections)==0 else 'tablet/read'+str(1+j%len(selections))
    def tile(d,c='white',num=False):
        name=d['text']
        if name=='正大光明':name+=('外' if d['p'][2]>2420 else '内')
        return pick((str(d['no'])+' ' if num else '')+name,key(d),c)
    for m,page in enumerate(selections):
        idx=[heading(f'匾额选读   {m+1} / {len(selections)}'),visible([text('额文右起。三方石额据照片转绘，其余字形拟排。下列各额另附图文出处。','gray')])]
        for k in range(0,len(page),3):
            idx.append(visible([tile(d,'gold'if j%2==0 else 'white')for j,d in enumerate(page[k:k+3])]))
        if len(selections)>1:idx.append(visible([pick('上一页',section(m-1)),pick('下一页',section(m+1),'yellow')]))
        idx.append(visible([pick('全录 '+str(len(rows))+' 幅','tablet/all','green'),pick('从头看',key(rows[0])),pick('总目','menu')]))
        save(section(m),idx)
    q=[heading('匾额全录'),visible([text('依工程原签号编排，按卷选景。','gray')])]
    for j,chap in enumerate(group):
        q.append(visible([pick(f"{chap[0][0]['no']:03} 至 {chap[-1][-1]['no']:03}",f'tablet/g{j}'),text(chap[0][0]['text']+' 至 '+chap[-1][-1]['text'],'white')]))
    q.append(visible([pick('选读','tablet','gold'),pick('总目','menu')]))
    save('tablet/all',q)

    for j,chap in enumerate(group):
        q=[heading('匾额分卷  '+str(j+1))]
        for k,page in enumerate(chap):
            q.append(visible([pick(f"{page[0]['no']:03} 至 {page[-1]['no']:03}",f'tablet/p{j*6+k}'),text(page[0]['text']+' 至 '+page[-1]['text'],'white')]))
        q.append(visible([pick('全录','tablet/all','gold'),pick('总目','menu')]))
        save(f'tablet/g{j}',q)
    for i,page in enumerate(pages):
        q=[heading('匾额  '+str(i+1)+' / '+str(len(pages)))]
        for k in range(0,len(page),2):
            q.append(visible([tile(d,'white' if j==0 else 'yellow',True)for j,d in enumerate(page[k:k+2])]))
        q.append(visible([pick('上页',f'tablet/p{(i-1)%len(pages)}'),pick('下页',f'tablet/p{(i+1)%len(pages)}'),pick('分卷',f'tablet/g{i//6}'),pick('选读','tablet','gold'),pick('总目','menu')]))
        save(f'tablet/p{i}',q)
    for i,d in enumerate(rows):
        u,h,v,yaw,pitch=d['view']['place']
        q=[f'tp @s {u+.5} {h} {v+.5} {yaw} {pitch}',heading(f"额 {d['no']:03}   {d['text']}"),
           visible([text('面'+d['sideName']+'   '+d['form']+'   ','gold'),text(d['note'],'white')])]
        if d['remark']:q.append(visible([text(d['remark'],'yellow')]))
        q.append(visible([text('就近游览点','gray'),pick(d['station'],f"s{d['near']:03}",'green')]))
        if d in focus:
            a=focus[(focus.index(d)+1)%len(focus)]
            q.append(visible([pick('下一处选读',key(a),'yellow'),text(a['text'],'white'),pick('本组选读',section(focus.index(d)//15))]))
        q.append(visible([pick('上一额',key(rows[i-1])),pick('下一额',key(rows[(i+1)%len(rows)])),pick('本页',f'tablet/p{i//10}'),pick('选读','tablet','gold'),pick('总目','menu')]))
        save(key(d),q)
    if (out/'刻漏钟盘.png').is_file():
        # A view of the south wall from the open bank. Keep the gallery landing in the southeast.
        a,b,c=1334,67,1498
        assert PAD[block(a,b-1,c)] and VACANT[block(a,b,c)] and VACANT[block(a,b+1,c)]
        # 钟盘腰檐用下半砖。按实际厚度检查视线，逐层包围整幅盘面。
        # 每个 Z 列取视锥在该列内最宽的水平跨度及总高度范围，向外取整。
        from blockstates import string
        z0=c+.5;h0=b+1.62;face=1481.065
        partial=[];cells=0
        for k in range(1481,c+1):
            t0=max(0.,(z0-k-1)/(z0-face))
            t1=min(1.,(z0-k)/(z0-face))
            assert t0<=t1
            lo=h0+(82.-h0)*t0;hi=h0+(87.-h0)*t1
            for x in range(math.floor(a+.5-3.5*t1),math.ceil(a+.5+3.5*t1)):
                for y in range(math.floor(lo),math.ceil(hi)):
                    cells+=1
                    val=block(x,y,k)
                    if VACANT[val]:continue
                    shape=string(val)
                    assert shape=='smooth_stone_slab[type=bottom,waterlogged=false]' and lo>y+.5,(x,y,k,shape,lo)
                    partial.append([x,y,k,lo-y-.5])
        for x in (1331.1,1334.5,1337.9):
            for y in (82.1,84.5,86.9):
                for q in np.linspace([a+.5,h0,z0],[x,y,face],160):
                    X,Y,Z=map(int,q)
                    val=block(X,Y,Z)
                    assert VACANT[val] or (string(val)=='smooth_stone_slab[type=bottom,waterlogged=false]' and q[1]>Y+.5),(q,NAME[val])
        dump(out/'clock-clearance.json',dict(eye=[a+.5,h0,z0],z=face,cells=cells,rays=9,slabs=partial))
        print('钟盘视线',cells,partial)
        pitch=-math.degrees(math.atan2(84.5-b-1.62,c+.5-1481.04))
        save('dial',[f'tp @s {a+.5} {b} {c+.5} 180 {pitch:.2f}',
            heading('慈云普护  ·  刻漏钟楼'),
            visible([text('面北，二层白盘下留红裙板。楼顶铜风鸟向西。','white')]),
            visible([text('据绢本第七景。水粉异本的指针方向不同，画中时刻未定。','gray')]),
            visible([pick('看东南面','geo/g0185'),pick('查图证','geo/r0185','yellow'),pick('慈云普护','s014','green'),pick('总目','menu')])])
        for path in ['s014','geo/g0185','time']:
            f=folder/(path+'.mcfunction')
            words=f.read_text('utf8').splitlines()
            if 'ymy:dial"'not in '\n'.join(words):
                save(path,words+[visible([pick('钟楼正南看盘','dial','gold'),text('依绢本针向，静态复原。','gray')])])
    verify_links(folder)
    dump(out/'views.json',rows)
    buf=io.StringIO();wr=csv.writer(buf,lineterminator='\n')
    wr.writerow(['原签号','题名','简体检索','匾面','朝向','额心 X','额心 Y','额心 Z','始图号','末图号','就近站点','落脚 X','落脚 Y','落脚 Z','偏航','俯仰','地图依据与推拟','取景说明','游戏指令'])
    for d in rows:
        wr.writerow([d['no'],d['text'],d['simple'],d['form'],d['sideName'],*d['p'],d['first'],d['first']+d['tiles']-1,d['station'],*d['view']['place'],d['note'],d['remark'],d['cmd']])
    (out/'匾额题名与取景.csv').write_text(buf.getvalue(),'utf-8-sig')
    print('题匾',len(rows),'另据材料',len(focus),'列表',len(pages),'站位复读',len(set(tuple(d['view']['place'][:3])for d in rows)),flush=True)
if __name__=='__main__'and sys.argv[1]=='game':game()
