"""泽兰堂西耳房内可翻页的西洋楼铜版册。按工作室编号 200 文件第 4 至 23 页顺序。
游戏展架为导览设施，史料未记该册悬展于此处。每幅由 9 × 5 张原版锁定地图拼合。
"""
from pathlib import Path
import sys,io,csv,json,hashlib
from functools import lru_cache
import numpy as np
from nbtlib import Byte,Int as I,Compound as C,List as L,String as S,ByteArray
import nbtlib as nb
from stage import ROOT,CACHE
from compose import check
from anvil import WORLD
from mapitems import palette,encode
from tour import file,text,visible
sheet=ROOT/'tmp'/'copper30'
D=json.loads((ROOT/'notes/copper.alternate.json').read_text('utf8'))
W,H=9,5
T=W*H
def sha(s):return hashlib.sha256(s).hexdigest()
def read(p):return json.loads(p.read_text('utf8'))
def dump(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=1),'utf8')
def tiles(a):
    assert a.shape==(128*H,128*W)
    return a.reshape(H,128,W,128).transpose(0,2,1,3).reshape(T,128,128).copy()
def join(a):
    assert a.shape==(T,128,128)
    return a.reshape(H,W,128,128).transpose(0,2,1,3).reshape(H*128,W*128).copy()
def compile_pages():
    import cv2,fitz
    from research import pdf,SRC,D as listing
    from PIL import Image
    check()
    src=SRC/listing[200]['档案']
    assert '超高清版' in src.name
    doc=pdf(200)
    assert doc.page_count==25 and len(D)==20
    sheet.mkdir(exist_ok=True)
    p=palette()
    # 以中性及暖色原版 MapColor 作误差扩散，避免细线旁出现亮蓝、粉绿斑点。
    r,g,b=p.astype('i2').T
    active=(r>=g-2)&(g>=b-2)&(r-g<40)&(r-b<84)
    inks=np.where(active&(np.arange(len(p))>=4))[0]
    idx=np.pad(inks,(0,256-len(inks)),mode='edge').astype('u1')
    pal=Image.new('P',(1,1));pal.putpalette(p[idx].ravel().tolist())
    info=[];a=[]
    for i,q in enumerate(D,1):
        check()
        assert q['key']==i and q['refs'][0][:2]==[200,i+3]
        f=doc[i+2];w,h=f.rect.width,f.rect.height
        scale=min((128*W-12)/w,(128*H-14)/h)
        bw,bh=round(w*scale),round(h*scale)
        pm=f.get_pixmap(matrix=fitz.Matrix(scale*2.5,scale*2.5),colorspace=fitz.csRGB,alpha=False)
        im=np.frombuffer(pm.samples,dtype='u1').reshape(pm.height,pm.width,3)
        raw=cv2.resize(im,(bw,bh),interpolation=cv2.INTER_AREA)
        # 等比缩入，包含页边与题款。仅在转成方块色表时补偿细线对比。
        image=np.full((H*128,W*128,3),(62,47,40),'u1')
        x,y=(W*128-bw)//2,(H*128-bh)//2
        image[y-3:y+bh+3,x-3:x+bw+3]=(153,113,68)
        image[y-1:y+bh+1,x-1:x+bw+1]=(98,72,52)
        fg=raw.astype('f')
        fg+=.71*(fg-cv2.GaussianBlur(fg,(7,7),1.03))
        image[y:y+bh,x:x+bw]=np.clip(fg,0,255).astype('u1')
        piece=Image.fromarray(image).quantize(palette=pal,dither=Image.Dither.FLOYDSTEINBERG)
        bits=idx[np.asarray(piece)]
        v=tiles(bits);a.append(v)
        assert (join(v)==bits).all() and int(bits.min())>=4 and int(bits.max())<=247
        out=f'{i:02}.png'
        Image.fromarray(p[bits]).save(sheet/out)
        base=cv2.GaussianBlur(raw,(9,9),1.9)
        diff=np.abs(cv2.GaussianBlur(p[bits][y:y+bh,x:x+bw],(9,9),1.9).astype('f')-base.astype('f'))
        info.append(dict(no=i,title=q['title'],source=200,page=i+3,bounds=[x,y,bw,bh],file=out,
                         pixelSha=sha(bits.tobytes()),mapsSha=sha(v.tobytes()),mae=round(float(np.mean(diff)),2)))
        print(i,q['title'],info[-1]['mae'],flush=True)
    allpages=np.stack(a)
    assert allpages.shape==(20,T,128,128) and len(set(q['mapsSha']for q in info))==20
    np.save(sheet/'atlas.npy',allpages,allow_pickle=False)
    dump(sheet/'plates.json',dict(book=src.name,sourceSha=sha(src.read_bytes()),canvas=[W,H],sha=sha(allpages.tobytes()),plates=info))
def load():
    data=read(sheet/'plates.json')
    pages=np.load(sheet/'atlas.npy',allow_pickle=False)
    assert sha(pages.tobytes())==data['sha'] and [e['title']for e in data['plates']]==[q['title']for q in D]
    return data,pages
def embed(out,plan,maps):
    info,a=load()
    start=plan['last']+1
    assert start==plan['first']+len(maps)
    for j,bits in enumerate(a[0]):
        y,z=79-j//W,745-j%W
        plan['panels'].append(dict(no=-18,text='泽兰堂西耳房铜版展卷',p=[4182,y,z],side='east',sid=0,tiles=1,base='dark_oak_planks',first=start+j,plateIndex=j))
        maps.append(bits)
    plan['last']+=T;plan['frames']+=T
    plan['copper']=dict(first=start,last=start+T-1,count=T,sha=info['plates'][0]['mapsSha'],bookSha=info['sha'],plate=1,
        caption='资料152页186与资料570页129记泽兰堂中藏一套铜版。游戏用资料200页4至23。西耳房的展架与翻页为游览设计。')
if __name__=='__main__'and sys.argv[1]=='build':compile_pages()


# 不使用计划任务、红石或常驻实体逻辑。每一格都限定西耳房、标签与附近玩家。
pos='4189.5 74 741.5 90 -7'
def swap(tile,num):
    assert 0<=tile<T and int(num)==num
    return ('execute if entity @s[x=4186.5,y=74,z=741.5,distance=..9] run item replace entity '+
        f'@e[type=minecraft:item_frame,tag=ymy_zl{tile:02},x=4182,y=77,z=741,distance=..6,limit=1] '+
        'container.0 with minecraft:filled_map{map:'+str(num)+'} 1')
@lru_cache(4)
def permitted(file):
    if not file.exists():return {}
    return {f"scroll/n{d['no']:02}":frozenset(swap(j,d['first']+j)for j in range(T)) for d in read(file)['plates']}

def install():
    from ingame import verify_links,pick,heading
    check()
    n=CACHE.name.removeprefix('stage')
    root=ROOT/'tmp'/('edition'+n)/WORLD
    folder=root/'data'
    shelf=CACHE/'tablets'
    dst=root/'datapacks/three_gardens/data/ymy/functions'
    start=read(shelf/'albums.json')['last']+1
    board=read(shelf/'installed.json')['copper']
    assert start-80==board['last']+1 and board['count']==T
    end=start+T*19-1
    assert int(nb.load(folder/'idcounts.dat')['data']['map'])in (start-1,end)
    def save(k,words):
        check()
        file(dst/(k+'.mcfunction'),words)
    def add(k,word):
        t=(dst/(k+'.mcfunction')).read_text('utf8').splitlines()
        if word not in t:save(k,t+[word])
    data,pages=load()
    assert data['sha']==board['bookSha'] and board['sha']==sha(pages[0].tobytes())
    submenu='scroll'
    q=[heading('泽兰堂   ·   西洋楼铜版二十幅'),visible([text('点图号到西耳房，待画架出现再点展开。换页会改变同室所见。','white')])]
    csvfile=io.StringIO()
    writer=csv.writer(csvfile,lineterminator='\n')
    writer.writerow(['幅次','题名','资料编号','文件页','展卷入口','换页指令','图号首','图号末','实景站','册页地图色号 SHA-256'])
    for i,d in enumerate(data['plates']):
        check()
        k=i+1;label=f"{k:02}  "+d['title'];id0=board['first']if k==1 else start+(k-2)*T
        assert d['no']==k and D[i]['key']==k and d['page']==k+3
        actual=[]
        for j,pic in enumerate(pages[i]):
            num=id0+j
            path=folder/f'map_{num}.dat'
            if k!=1:
                tag=encode(dict(dimension=S('minecraft:overworld'),xCenter=I(4182),zCenter=I(745-j%W),scale=Byte(0),
                    trackingPosition=Byte(0),unlimitedTracking=Byte(0),locked=Byte(1),
                    colors=ByteArray(pic.flatten().view('i1')),banners=L[C](),frames=L[C]()))
                if path.is_file():assert tag==nb.load(path)
                else:tag.save(path)
            raw=nb.load(path)['data']['colors'].tobytes()
            assert raw==pic.tobytes()
            actual.append(raw)
        assert sha(b''.join(actual))==d['mapsSha']
        go=f'scroll/p{k:02}';show=f'scroll/n{k:02}'
        entry=f'copper/n{k:02}'
        d.update(first=id0,last=id0+T-1,arrival=go,action=show,entry=entry,station=D[i]['no'],points=D[i]['ids'])
        writer.writerow([k,d['title'],200,d['page'],'/function ymy:'+go,'/function ymy:'+show,id0,id0+T-1,d['station'],d['mapsSha']])
        extra=visible([pick('到西耳房展开这幅图',go,'gold'),pick('全册','scroll')])
        add(entry,extra)
        save(go,['tp @s '+pos,heading('泽兰堂西耳房   ·   '+label),
            visible([text('等木架与画面出现后点展开。多人同室共看一张图。','white')]),
            visible([pick('展开第'+str(k)+'幅',show,'gold'),pick('目录','scroll'),pick('查图',entry)]),
            visible([text('资料 152 页 186 记有此册。西耳房的展架和翻页方式为本次游览设计。','gray')])])
        save(show,[swap(j,id0+j)for j in range(T)]+[
            visible([text('铜版 '+label+'   ','gold'),text('资料 200  文件页 '+str(k+3),'gray')]),
            visible([pick('上幅',f'scroll/n{(k-2)%20+1:02}'),pick('下幅',f'scroll/n{k%20+1:02}'),pick('全册','scroll','yellow'),pick('图证',entry),pick('去实景',f"s{d['station']:03}",'green')]),
            visible([text('限堂内展架。若画面尚未出现，可回到架前再展开。','gray'),pick('到架前',go,'gold'),pick('重显',show)])])
    for j in range(0,20,3):
        q.append(visible([pick(f"{d['no']:02} "+d['title'],d['arrival'],'white' if (j+l)%2==0 else 'yellow') for l,d in enumerate(data['plates'][j:j+3])]))
    q.append(visible([pick('泽兰堂','s071','green'),pick('图证','copper'),pick('总目','menu')]))
    save('scroll',q)
    for k in ['menu','copper','s071','geo/g0744','album']:
        add(k,visible([pick('泽兰堂展卷','scroll','gold'),text('西洋楼铜版二十幅 · 可在西耳房翻页','gray')]))
    encode(dict(map=I(end))).save(folder/'idcounts.dat')
    assert len(list(folder.glob('map_*.dat')))==end+1
    data.update(first=board['first'],other=start,last=end,amount=T*20,extra=T*19,position=pos)
    (shelf/'铜版展卷.csv').write_text(csvfile.getvalue(),'utf-8-sig')
    dump(shelf/'copper.json',data)
    permitted.cache_clear()
    verify_links(dst)
    print('COPPER',start,end,len(data['plates']),data['sha'])
if __name__=='__main__'and sys.argv[1]=='install':install()
