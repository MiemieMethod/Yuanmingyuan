"""Right-to-left inscription maps for Java. Preserve the editable Archivox signs.
The Zao garden stone reliefs use the two photographed inscriptions in volume 152.
All board geometry is computed from the assembly. No files in a user save are read.
"""
from pathlib import Path
import math,sys,os,json,zlib,hashlib,collections,shutil,struct,uuid,io
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from blockstates import NAME,PROP,sid,AIR
from compose import check,load_region
from anvil import WORLD,LOW,VERSION,read_chunk,decode_chunk
from stage import ROOT,CACHE
from mapitems import palette,encode
import nbtlib as nb
from nbtlib import Byte,ByteArray,Int as I,IntArray,Double,Float,Compound as C,List as L,String as S
FIRST=246
AXES={'south':(0,1,3,0),'north':(0,-1,2,180),'east':(1,0,5,270),'west':(-1,0,4,90)}
FORM={'blue_terracotta':'青地','dark_oak_planks':'木地','polished_blackstone':'墨地'}
CITED={
'綺吟堂':('黑漆','资料2页159注4油作第411款。页161、164所记曲墙北三间，额拟南向圆光门。'),
'峭蒨居':('黑漆','资料2页159注4油作第411款。页162、165所见北岸山前小榭，额拟南向。'),
'影山樓':('黑漆','资料2页159注4油作第411款。页160、162、165所见西北三间二层楼，额拟在上檐东向。'),
'靜嘉軒':('黑漆','资料2页159注4油作第411款。页160、162、164至165和资料152页122图3，额拟朝东月台。'),
'湛存齋':('黑漆','资料2页159注4油作第411款。页160、162、164所见悬山小斋，额拟在东檐。'),
'啟秀亭':('黑漆','资料2页159注4，乾隆二十年油作第411款列御笔启秀亭，记黑漆金字。现用楷体拟排，南向挂位推拟。'),
'丹梯':('黑漆','资料2页159注4，乾隆二十年油作第411款列御笔丹梯，记黑漆金字。现用楷体拟排，南向挂位推拟。'),
'含清':('青地','资料1页139图63、页140表七，慎德堂咸丰九年柱缝题记。匾高、书体、颜色推拟。'),
'仁恩申慕':('青地','资料1页139图63与页140表七，第三字按原注取申。颜色和匾式推拟。'),
'天宇空明':('青地','资料44方壶胜境图北岸可见明间暗额。资料570页88记殿名，题字据殿名补拟。'),
'澄景堂':('青地','前后两殿见资料44方壶胜境图与资料570页88。借后堂名拟题，字形、颜色推拟。'),
'味腴書屋':('青地','资料5页59正文作屋，同页诗引与资料570页116另作室。暂取屋，颜色、书体与挂高推拟。'),
'天關':('拟石额','资料152页182、570页127。样071-1标出天关，御书石额无清晰拓片，据释文拟排两字。'),
'澤蘭堂':('木地','资料3页76地盘题签、152页186外檐题名。堂取楠木本色，匾形依游戏尺度推排。'),
'愛山樓':('墨地','资料3页69、74。南北两图可见五开间二层爱山楼，匾额及挂位为游览提示。'),
'熙春洞':('拟石额','资料570页129、130。2005年石额照片可辨斜卷纹边，字迹漫漶。用释文拟字，未摹残笔。'),
'翠交軒':('雕龙铜字','资料152页186、570页129。扫金罩漆雕龙铜字。按三字右读，铜色、龙形与龙数推拟。'),
'履信思順':('青地','资料152页186记乾隆题额悬于轩内。挂位、板式和书体按游戏尺度推排。'),
'浮玉':('青地','资料3页71图33、152页186。熙春洞西侧三间屋。御笔依题名排字，东向悬挂推拟。'),
'素懷':('青地','资料3页71图33、152页186。熙春洞东侧三间屋。御笔依题名排字，西向悬挂推拟。'),
'普香界':('石额','资料570页126，2002年照片。原刻从右起，三字据照片转绘。城关高程、石框、尺寸与设色为推定。'),
'福佑大千':('青地','资料3页51、资料570页125。倒座楼檐下额。资料5页156释作福祐大千。取两本所见佑字，位置与书体为拟。'),
'光明性海':('墨地','资料570页125记工字殿内额，资料3页53指后殿。暂悬后殿当心间，未摹御笔。'),
'靜娛書屋':('木地','样069-1图签，资料3页51、53。书屋名作导览提示，未确定原有外檐匾式。'),
'翠照':('石额','资料152页70图1，原石右起读。照字下四点相连。题字依照片明暗转绘，石框、灰度、尺寸和门位推定。'),
'綺交':('石额','资料152页70图2，原石右起读。依斜拍照片校正透视后转绘。石框、灰度、尺寸和门位推定。'),
'雲竇':('青地','资料3页52图21云窦题签在澄光阁西。题位、字形和设色为拟。'),
'松關':('青地','资料3页52图21松关题签在澄光阁东。题位、字形和设色为拟。'),
'蓮花法藏':('九龙','资料570页54。藏经楼九龙边铜镀金字。龙姿和底色为拟。'),
'理心樓':('粉油','资料3页32注二。乾隆三十六年油木作记玉粉油板蓝字，挂在上层南檐为推拟。'),
'妙證無聲':('九龙','资料570页54。九龙边，铜镀金字。底色、龙姿与边饰布局为推拟。'),
'蘊真齋':('黑漆','资料570页117。外檐黑漆金字。'),
'海晏堂':('楠木','资料570页153。堂内西式楠木金字横匾。装饰与木色为拟。'),
'方壺勝境':('青地','资料570页86。楼上外檐铜镀金字，底色为拟。'),
'瓊華樓':('青地','资料570页87。外檐铜镀金字，底色为拟。'),
'鴻慈永祜':('青地','资料570页55。牌楼铜镀金字。'),
'綺春園':('木地','资料570页163。宫门内檐金字。'),
'極樂世界':('墨地','资料2页65注二。雍正九年长六尺八寸，高二尺。本版取5格衬板，在板内按3.4比1定匾面。'),
'合翠':('青地','资料3文件页52图21。题签在西侧，廊门内额的形式与挂法均为推拟。'),
'平遠':('青地','资料3文件页52图21。题签在东侧，廊门内额的形式与挂法均为推拟。'),
'福':('斗方','资料569页29。御座正上匾下的福字斗方。红地、金字为游戏设色。'),
'正大光明':('青地','资料569页27、29。外檐题字与御座上方匾额。底色、字样按游戏尺度拟排。')}
def typ(txt,xyz,base):
    if txt=='圓明園' and xyz==[1304,78,2184]:
        return '紫檀九龙','资料1页65注一。南所前殿紫檀木雕九龙边，铜镀金字，雍正六年挂。作为晚期延续处理。'
    return CITED.get(txt,(FORM.get(base,'木地'),'照原模型题名摹排。未以此处颜色、边饰或字样指认历史原件。'))
def sha(b):return hashlib.sha256(b).hexdigest()
def dump(f,o):
    check();f.write_text(json.dumps(o,ensure_ascii=False,indent=1),'utf8')
def read(f):return json.loads(f.read_text('utf8'))
def region(p):return (p[0]//512,p[2]//512)
def facepos(d,j):
    dx,dz,_,_=AXES[d['side']]
    x,y,z=d['p'];k=j-d['tiles']//2
    return x+k*dz,y,z-k*dx
def backing(d,j):
    x,y,z=facepos(d,j);dx,dz,_,_=AXES[d['side']]
    return x-dx,y,z-dz
def infer(folder):
    import functools
    @functools.lru_cache(4)
    def blockarea(rx,rz):return load_region(rx,rz,folder)
    def block(p):
        x,y,z=p
        return int(blockarea(*region(p))[z%512,y-LOW,x%512])
    signs=read(folder/'plaques.json')
    picked=[];skip=[];taken=set();n=FIRST
    rows=sorted(enumerate(signs,1),key=lambda t:(region(t[1]),t[0]))
    for idx,(x,y,z,words)in rows:
        check()
        p=[x,y,z];t=''.join(words)
        i=block(p);s=PROP[i].get('facing')
        assert s in AXES and NAME[i].endswith('_wall_sign'), (idx,t,p,NAME[i])
        d={'no':idx,'p':p,'text':t,'side':s,'sid':i,'tiles':1}
        base=NAME[block(backing(d,0))]
        form,note=typ(t,p,base)
        options=([1] if t=='福' else [5] if t=='普香界' else [3] if form in ('石额','拟石额') else [5,3,1] if base in FORM else [3,1] if len(t)<4 or t=='理心樓' else [5,3,1])
        for width in options:
            d['tiles']=width
            if not all(NAME[block(backing(d,j))]==base for j in range(width)):continue
            if any(block(facepos(d,j))!=AIR for j in range(width)if j!=width//2):continue
            if any(facepos(d,j) in taken for j in range(width)):continue
            taken.update(facepos(d,j)for j in range(width))
            d.update(form=form,note=note,base=base)
            picked.append(d)
            break
        else:skip.append([idx,t,p,base])
    picked.sort(key=lambda d:d['no'])
    for d in picked:d['first']=n;n+=d['tiles']
    return dict(edition='1.20.1',tablets=picked,first=FIRST,last=n-1,frames=n-FIRST,passed=len(picked),existing=len(signs),retained=sorted(skip))
def derive(folder,out,plan):
    # Only the central wall sign of each approved inscription is moved into the map layer.
    # Everything behind and around the mounting plane remains the same, including air variants.
    originals=read(folder/'plaques.json')
    remove={tuple(d['p']):d['sid']for d in plan['tablets']}
    assert len(remove)==plan['passed']
    remain=[r for r in originals if tuple(r[:3])not in remove]
    assert len(remain)==len(plan['retained'])
    out.mkdir()
    dump(out/'plaques.json',remain)
    for k in ['visits','model','zones','overlap']:shutil.copyfile(folder/(k+'.json'),out/(k+'.json'))
    by=collections.defaultdict(list)
    for (x,y,z),state in remove.items():by[x//512,z//512].append((z%512,y-LOW,x%512,state))
    n=0
    for f in sorted(folder.glob('*.deflate')):
        check();key=tuple(map(int,f.stem.split('-')))
        if key not in by:shutil.copyfile(f,out/f.name);continue
        a=load_region(*key,folder);b=a.copy()
        for z,y,x,v in by[key]:
            assert a[z,y,x]==v and NAME[v].endswith('_wall_sign')
            b[z,y,x]=AIR
        assert np.count_nonzero(a!=b)==len(by[key])
        n+=len(by[key])
        (out/f.name).write_bytes(zlib.compress(b.tobytes(),1))
    assert n==len(remove)

def design(d):
    """Map pigment indices, from the face of the building. 128 pixels is one block."""
    t,style=d['text'],d['form']
    if style=='石额':
        import stone_relief
        return stone_relief.project(t,d['tiles'])
    w=d['tiles']*128
    if w==128 and t!='福':
        # Small hanging plaques have a single safe face. Keep the strokes big.
        # A dark surround stands for the local mounting board.
        wall={'dark_prismarine':91,'blue_terracotta':100,'black_terracotta':119,
              'smooth_sandstone':56,'chiseled_quartz_block':56,'dark_oak_planks':105}.get(d.get('base'),59)
        a=Image.new('L',(128,128),wall)
        dr=ImageDraw.Draw(a)
        h=27 if len(t)>3 else 34 if len(t)>2 else 43
        dr.rectangle((0,64-h-3,127,64+h+3),116)
        dr.rectangle((1,64-h-2,126,64+h+1),fill=103 if style=='青地' else 207,outline=160,width=2)
        dr.rectangle((4,64-h+1,123,64+h-2),outline=161,width=1)
        font=ImageFont.truetype('C:/Windows/Fonts/simkai.ttf',184)
        advance=112./len(t)
        for j,ch in enumerate(t):
            raw=Image.new('L',(260,260))
            ImageDraw.Draw(raw).text((130,130),ch,font=font,fill=255,stroke_width=4,anchor='mm')
            glyph=raw.crop(raw.getbbox())
            ratio=min((advance-1)/glyph.width,(h*1.48)/glyph.height)
            tile=glyph.resize((round(glyph.width*ratio),round(glyph.height*ratio)),Image.Resampling.LANCZOS)
            px=round(120-(j+.5)*advance-tile.width/2);py=round(64-tile.height/2)
            a.paste(116,(px+1,py+1,px+1+tile.width,py+1+tile.height),tile.point(lambda x:255 if x>80 else 0))
            a.paste(161,(px,py,px+tile.width,py+tile.height),tile.point(lambda x:255 if x>60 else 0))
        return np.array(a)
    a=Image.new('L',(w,128),119)
    dr=ImageDraw.Draw(a)
    L=dr.line
    def edge(p,margin,u,v):
        n=p+margin
        L([(w-1-n,127-p),(n,127-p),(n,p),(w-1-n,p)],u)
        L([(w-1-n,p),(w-1-n,127-p),(n,127-p)],v)
    def strip(x,y,X,Y,c):
        if x<=X and y<=Y:dr.rectangle((x,y,X,Y),fill=c)
    bronze=style=='雕龙铜字'
    plainstone=style=='拟石额'
    gilded='九龙'in style or bronze
    g=style=='粉油'
    panel={'雕龙铜字':(119,116),'拟石额':(45,27),'青地':(103,100),'紫檀九龙':(217,216),'九龙':(119,116),'木地':(207,205),'黑漆':(119,116),'墨地':(119,117),'楠木':(104,105),'粉油':(57,58),'斗方':(208,210)}[style]
    off=round((w-3.4*128)/2)if t=='極樂世界'else 0
    # Leave the black support visible outside an earlier, narrower recorded tablet.
    strip(off,0,w-1-off,127,panel[0])
    if style=='楠木':
        for j in range(10,121,3):
            line=[(x,j+int(math.sin(x*.04+j*.09)+math.sin(x*.012-j*.02)))for x in range(9,w-9,4)]
            L(line,105 if j%4 else 137)
    for k,hi,lo in [(1,137,175),(2,162,160),(3,9,137),(4,161,160),(5,105,207),(6,175,119)]:
        edge(k,off,hi,lo)
    if style=='斗方':
        # Square seal-like presentation without a fabricated imperial seal or signature.
        edge(8,0,161,160);edge(12,0,121,161)
        strip(14,14,113,113,210)
    if gilded:
        # Profile motifs: five along the upper rail, four along the lower. The count is
        # recorded, while the exact placement, claws, scale pattern, and carving are not.
        def dragon(cx,cy,sg):
            def P(x,y):return (int(cx+sg*x),int(cy+y))
            def ln(seq,c,q=1):L([P(x,y)for x,y in seq],c,width=q,joint='curve')
            def dot(x,y,r,c):
                f,h=P(x,y);dr.ellipse((f-r,h-r,f+r,h+r),fill=c)
            line=[(-34,0),(-29,-2),(-30,1),(-26,3),(-20,2),(-14,-3),(-9,-4),(-4,-2),(1,3),(6,4),(13,0),(15,-3),(19,-2)]
            ln(line,136,5);ln(line,162,3);ln([(x,y-1)for x,y in line],9)
            for i,j in [(-13,-2),(2,1),(9,1)]:
                ln([(i,j),(i-4,j+2),(i-1,5),(i+4,4)],161,1)
                ln([(i-1,4),(i+1,6)],9)
            dot(19,-1,4,162)
            ln([(20,0),(25,1),(26,3),(23,2),(20,3)],9,2)
            ln([(21,-3),(26,-1),(21,0)],9,2)
            ln([(17,-3),(13,-6),(10,-5),(6,-6)],9)
            ln([(17,-3),(12,-2),(9,-4)],162)
            ln([(24,1),(29,4),(32,3)],161)
            dot(21,-2,1,119);dot(32,-2,2,122)
        for count,y in (((4,13),(4,114)) if bronze else ((5,13),(4,114))):
            for i in range(count):
                dragon(18+(w-36)*(i+.5)/count,y,1 if i<count/2 else -1)
        edge(20,1,161,161);edge(22,1,136,160)
    elif style!='斗方':
        edge(10,off,162 if not g else 100,160 if not g else 103)
        edge(12,off,160 if not g else 100,137 if not g else 103)
        for sx in [1,-1]:
            for sy in [1,-1]:
                def points(line):
                    return [((x+off if sx==1 else w-1-off-x),(y if sy==1 else 127-y))for x,y in line]
                if style=='楠木':
                    for j in range(3):
                        theta=np.arange(-1.6,7.9,.115)
                        R=8-.68*(theta+1.6)
                        L(points(zip(24+14*j+R*np.cos(theta),24+R*np.sin(theta))),9,2)
                    L(points([(10,49),(15,47),(19,42),(20,39),(23,38),(31,37),(34,33)]),162,2)
                else:
                    L(points([(12,39),(19,39),(19,22),(27,22),(27,29),(23,29),(23,26)]),100 if g else 162,2)
                    L(points([(36,12),(36,19),(18,19),(18,33),(12,33)]),101 if g else 9,2)
                    stripx=points([(30,22),(33,22),(33,27),(30,27),(30,22)])
                    L(stripx,103 if g else 161)
    # Render individual glyphs, in traditional reading order, right to left.
    stylefont=ImageFont.truetype('C:/Windows/Fonts/simkai.ttf',180)
    mask=Image.new('L',a.size)
    space=(w-2*off-(82 if style=='楠木' else 64)) if len(t)>1 else w-28
    advance=min(153,space/len(t))
    hmax=75 if gilded else 91 if style!='斗方' else 94
    gw=min(hmax+3,advance*.92)
    for i,ch in enumerate(t):
        line=Image.new('L',(270,270))
        ImageDraw.Draw(line).text((135,135),ch,font=stylefont,fill=255,stroke_width=2,anchor='mm')
        box=line.getbbox()
        if not box:raise ValueError((t,ch))
        ink=line.crop(box)
        ratio=min(gw/ink.width,hmax/ink.height)
        ink=ink.resize((max(1,round(ink.width*ratio)),max(1,round(ink.height*ratio))),Image.Resampling.LANCZOS)
        cx=w/2+(.5*(len(t)-1)-i)*advance
        mask.paste(ink,(round(cx-ink.width/2),round(64-ink.height/2)))
    m=np.array(mask)
    valid=m>=98
    a=np.array(a)
    a[np.roll(np.roll(valid,3,axis=1),3,axis=0)]=56 if g else 119
    a[(m>=48)&~valid]=94 if g else 137
    row,col=np.indices(a.shape)
    pigment=np.where((2*row+col//8)%67>52,101,103) if g else np.where((row+col//5)%57<17,10,122)
    if bronze:
        pigment=np.where((row+col//6)%45<17,61,62)
    if plainstone:
        # 浅色石心、压边。熙春洞按2005年照片上下斜卷边，不臆补已失书迹。
        from stone_relief import GREYS
        import cv2
        x,y=col,row
        inward=np.minimum(np.minimum(x,w-1-x),np.minimum(y,127-y))
        rng=np.random.default_rng(1835)
        rough=cv2.GaussianBlur(rng.normal(0,8,(128,w)).astype('f'),(3,3),.58)
        s=167+rough+3*np.sin(x/26+y/20)
        lip=np.where(y<64,1,-1)
        s+=np.where(inward<=3,lip*18-25,0)
        if t=='熙春洞':
            p=np.where(np.minimum(x,w-1-x)<np.minimum(y,127-y),y,x)
            h=np.clip(1-((inward-10.)/7)**2,0,1)
            roll=np.sin((p+inward*.59*lip)*.47)
            s+=h*(roll*18+lip*7-6)
            s[inward==17]-=25
            s[inward==18]+=23
        else:
            s[inward==9]-=36
            s[inward==11]+=24
        s[valid]-=91
        s[valid&~np.roll(valid,1,axis=0)]-=23
        s[~valid&np.roll(valid,2,axis=0)]+=25
        grey=palette()[GREYS,0].astype('f')
        return GREYS[np.abs(s[:,:,None]-grey).argmin(axis=2)]
    a[valid]=pigment[valid]
    a[valid&~np.roll(valid,-1,axis=0)]=100 if g else 161
    a[valid&~np.roll(valid,1,axis=0)]=102 if g else 58
    return a

def swatch(root):
    from PIL import Image
    bits=palette()
    sheets=[('圓明園','紫檀九龙',5),('正大光明','青地',5),('妙證無聲','九龙',5),('理心樓','粉油',3),('蘊真齋','黑漆',5),('海晏堂','楠木',5),('極樂世界','墨地',5),('福','斗方',1)]
    board=Image.new('RGB',(696,8*139+16),(100,84,68))
    for j,(text,form,width)in enumerate(sheets):
        image=Image.fromarray(bits[design(dict(text=text,form=form,tiles=width))])
        board.paste(image,((696-image.width)//2,13+139*j))
    board.save(root)
if __name__=='__main__' and sys.argv[1]=='sample':
    swatch(Path('tmp/plaques20/draft-a.png'))
    labels=read(CACHE/'grid/plaques.json')
    chars=set(''.join(''.join(p[3])for p in labels))
    font=ImageFont.truetype("C:/Windows/Fonts/simkai.ttf",84)
    print('字形',len(chars),[c for c in chars if bytes(font.getmask(c))==bytes(font.getmask('\U0010ffff'))])
    x=infer(CACHE/'grid')
    print(x['passed'],x['frames'],[(t[1],t[3])for t in x['retained']][:64])
    dump(Path('tmp/plaques20/plan19.json'),x)


def images(out,plan):
    bits=palette()
    maps=[]
    ink=ImageFont.truetype('C:/Windows/Fonts/simkai.ttf',84)
    unassigned=bytes(ink.getmask('\U0010ffff'))
    for d in plan['tablets']:
        check()
        assert all(ink.getmask(ch).getbbox() and bytes(ink.getmask(ch))!=unassigned for ch in d['text'])
        a=design(d)
        assert a.shape==(128,d['tiles']*128)and a.min()>=4 and a.max()<248
        assert FIRST+len(maps)==d['first']
        for k in range(d['tiles']):
            maps.append(a[:,128*k:128*k+128].copy())
    if int(CACHE.name.removeprefix('stage'))>=21:
        import dial
        dial.embed(out,plan,maps)
    if int(CACHE.name.removeprefix('stage'))>=27:
        import shenjiang
        shenjiang.embed(out,plan,maps)
    if int(CACHE.name.removeprefix('stage'))>=29:
        import fahui_tiles
        fahui_tiles.embed(out,plan,maps)
    if int(CACHE.name.removeprefix('stage'))>=31:
        import laoshaonian
        laoshaonian.embed(out,plan,maps)
    if int(CACHE.name.removeprefix('stage'))>=33:
        import bookcase
        bookcase.embed(out,plan,maps)
    if int(CACHE.name.removeprefix('stage'))>=35:
        import xianfa
        xianfa.embed(out,plan,maps)
    if int(CACHE.name.removeprefix('stage'))>=48:
        import lanplate
        lanplate.embed(out,plan,maps)
    if int(CACHE.name.removeprefix('stage'))>=30:
        import copperbook
        copperbook.embed(out,plan,maps)
    tiles=np.stack(maps).astype('u1')
    assert len(tiles)==plan['frames']
    np.save(out/'strokes.npy',tiles,allow_pickle=False)
    np.save(out/'ink.npy',bits[tiles],allow_pickle=False)
    plan['pixelSha256']=sha(tiles.tobytes())
    plan['glyphs']=len(set(''.join(d['text']for d in plan['tablets'])))
    plan['note']='书写自右向左。普香界与藻园两方石额据照片转绘，其余用楷体拟排，未摹御笔。边饰和纹样为推演。有明确出处的内容逐项注明，其他沿用工程题名及匾板位置。正面为从左至右编号的原版锁定地图。'
    dump(out/'tablets.json',plan)
    for i in range(0,len(plan['tablets']),20):
        page=Image.new('RGB',(1328,1428),(67,50,43))
        for j,d in enumerate(plan['tablets'][i:i+20]):
            idx=d['first']-FIRST
            a=Image.fromarray(bits[np.concatenate(tiles[idx:idx+d['tiles']],axis=1)])
            page.paste(a,(332+(j%2)*664-a.width//2,11+142*(j//2)))
        page.save(out/f'额面{i//20+1:02}.png')
def prepare(n,study=False):
    assert CACHE.name=='stage'+n
    check()
    b=ROOT/'tmp'/'plaques20'if study else CACHE
    out=b/'tablets';folder=CACHE/'grid'
    plan=infer(folder)
    out.mkdir()
    images(out,plan)
    print('题匾',plan['passed'],'字数',plan['glyphs'],'原牌',len(plan['retained']),'地图',plan['frames'],plan['pixelSha256'],flush=True)
    print('色样',collections.Counter(d['form'] for d in plan['tablets']),flush=True)
    if study:return
    assert all(t in {d['text']for d in plan['tablets']}for t in ('福','海晏堂','妙證無聲','蓮花法藏','理心樓','正大光明'))
    derive(folder,b/'lettergrid',plan)
    if int(n)>=73:
        import xiaweislot63
        xiaweislot63.place(b,plan)
    if int(n)>=37:
        import aviarybase
        aviarybase.prepare()
    if int(n)>=38:
        import moonbase
        moonbase.prepare()
    if int(n)>=39:
        import rotundabase
        rotundabase.patch()
    if int(n)>=40:
        import pillarbase
        pillarbase.prepare()
    if int(n)>=43:
        import zodiacbase
        zodiacbase.prepare()
    if int(n)>=45:
        import featherbase
        featherbase.prepare()
    if int(n)>=46:
        import wenbase
        wenbase.prepare()
    if int(n)>=47:
        import lionbase
        lionbase.prepare()
    if int(n)>=48:
        import lanbase
        lanbase.prepare()
    if int(n)>=49:
        import fountainbase
        fountainbase.prepare()
    if int(n)>=50:
        import huntbase
        huntbase.prepare()
    if int(n)>=51:
        import spirebase
        spirebase.prepare()
    if int(n)>=52:
        import cascadebase
        cascadebase.prepare()
    if int(n)>=53:
        import screenbase
        screenbase.prepare()
    if int(n)>=55:
        import urnbase
        urnbase.prepare()
    if int(n)>=56:
        import obeliskbase
        obeliskbase.prepare()
    if int(n)>=57:
        import baroquebase
        baroquebase.prepare()
    print('匾面与原签数组分存',flush=True)
def board_tag(d,k,colorbits):
    x,y,z=facepos(d,k)
    return encode(dict(dimension=S('minecraft:overworld'),xCenter=I(x),zCenter=I(z),scale=Byte(0),
        trackingPosition=Byte(0),unlimitedTracking=Byte(0),locked=Byte(1),
        colors=ByteArray(colorbits.flatten().view('i1')),banners=L[C](),frames=L[C]()))
def display(d,k):
    x,y,z=facepos(d,k)
    dx,dz,face,yaw=AXES[d['side']]
    m=d['first']+k
    uid=uuid.uuid5(uuid.UUID('fc8f81e8-20a8-40a4-851e-3b945fe5165b'),'tablet.1/%d,%d,%d'%(x,y,z))
    return C(dict(id=S('minecraft:item_frame'),UUID=IntArray(list(struct.unpack('>iiii',uid.bytes))),Tags=L[S]([S('ymy_tablet')]+([S('ymy_zl%02d'%d['plateIndex'])] if 'plateIndex'in d else [])),
      Pos=L[Double]([Double(x+.5-.46875*dx),Double(y+.5),Double(z+.5-.46875*dz)]),
      Motion=L[Double]([Double(0)]*3),Rotation=L[Float]([Float(yaw),Float(0)]),
      TileX=I(x),TileY=I(y),TileZ=I(z),Facing=Byte(face),ItemRotation=Byte(0),ItemDropChance=Float(0),
      Invisible=Byte(1),Fixed=Byte(1),Invulnerable=Byte(1),Silent=Byte(1),
      Item=C(dict(id=S('minecraft:filled_map'),Count=Byte(1),tag=C(dict(map=I(m)))))))

if __name__=='__main__' and sys.argv[1] in ('study','prepare'):
    prepare(sys.argv[2],sys.argv[1]=='study')


def entity_volume(rx,rz,chunks):
    result=bytearray(8192)
    for (x,z),entries in sorted(chunks.items()):
        assert x//32==rx and z//32==rz and len(result)%4096==0
        out=io.BytesIO()
        nb.File({'DataVersion':I(VERSION),'Position':IntArray([x,z]),'Entities':L[C](entries)}).write(out)
        packed=b'\x02'+zlib.compress(out.getvalue(),7)
        body=struct.pack('>I',len(packed))+packed
        body+=bytes(-len(body)%4096)
        assert len(body)//4096<=255
        k=(x%32+32*(z%32))*4
        struct.pack_into('>I',result,k,((len(result)//4096)<<8)|(len(body)//4096))
        struct.pack_into('>I',result,k+4096,1798156800)
        result.extend(body)
    return bytes(result)
def check_volume(rx,rz,b,chunks):
    seen=set()
    for k in range(1024):
        loc=int.from_bytes(b[4*k:4*k+4],'big')
        coord=rx*32+k%32,rz*32+k//32
        assert bool(loc)==(coord in chunks)
        if not loc:continue
        page=loc>>8;length=loc&255
        assert 0<length and 2<=page<page+length<=len(b)//4096
        for j in range(page,page+length):
            assert j not in seen
            seen.add(j)
        a=page*4096;size=int.from_bytes(b[a:a+4],'big')
        assert 1<size<=length*4096-4 and b[a+4]==2
        stream=io.BytesIO(zlib.decompress(b[a+5:a+4+size]))
        q=nb.File.parse(stream)
        assert len(stream.getvalue())==stream.tell()and int(q['DataVersion'])==VERSION
        assert tuple(q['Position'])==coord and list(q['Entities'])==chunks[coord]
    assert seen==set(range(2,len(b)//4096))
def install(n):
    import mural,functools
    check()
    assert CACHE.name=='stage'+n
    out=CACHE/'tablets'
    world=ROOT/'tmp'/('edition'+n)/WORLD
    assert (world/'level.dat').exists() and not (world/'session.lock').exists()
    folder=world/'data';ents=world/'entities'
    plan=read(out/'tablets.json')
    pixels=np.load(out/'strokes.npy',allow_pickle=False)
    assert pixels.shape==(plan['frames'],128,128)and pixels.dtype==np.uint8
    assert sha(pixels.tobytes())==plan['pixelSha256']
    assert np.array_equal(palette()[pixels],np.load(out/'ink.npy',allow_pickle=False))
    assert read(CACHE/'lettergrid/plaques.json')==read(world.parent/'plaque.json')
    assert plan['existing']==plan['passed']+len(read(world.parent/'plaque.json'))
    count=folder/'idcounts.dat'
    assert int(nb.load(count)['data']['map'])in (FIRST-1,plan['last'])
    banks=collections.defaultdict(lambda:collections.defaultdict(list))
    cards=set();record=[];uuids=set();points=set()
    @functools.lru_cache(8)
    def grid(cx,cz):return decode_chunk(read_chunk(world,cx,cz))
    def get(p):
        x,y,z=p
        return int(grid(x//16,z//16)[z%16,y+64,x%16])
    def add(e):
        x,y,z=[int(e['Tile'+k])for k in 'XYZ']
        uid=tuple(e['UUID'])
        m=int(e['Item']['tag']['map'])
        assert (x,y,z)not in points and uid not in uuids and m not in cards
        cards.add(m);points.add((x,y,z));uuids.add(uid)
        banks[x//512,z//512][x//16,z//16].append(e)
    for i in range(mural.ROWS):
        for j in range(mural.COLS):add(mural.frame(i,j))
    assert len(cards)==108
    for d in plan['tablets']+plan.get('panels',[]):
        check()
        for k in range(d['tiles']):
            p=facepos(d,k);q=backing(d,k)
            assert get(p)==AIR and (NAME[get(q)]==d['base'] if d['base'] else NAME[get(q)]in {'smooth_sandstone','calcite','black_concrete','gray_terracotta'}),(d,p,q,NAME[get(p)],NAME[get(q)])
            m=d['first']+k
            e=display(d,k);add(e)
            record.append([m,*p,int(e['Facing']),d['no']])
    assert cards==set(range(138,plan['last']+1))
    payload={f'r.{rx}.{rz}.mca':entity_volume(rx,rz,chunks) for (rx,rz),chunks in banks.items()}
    assert {f.name for f in ents.iterdir()}<=set(payload)
    assert (ents/'r.2.4.mca').read_bytes()in(mural.entity_bytes(),payload['r.2.4.mca'])
    bfolder=out/'entity-source'
    bfolder.mkdir(exist_ok=True)
    for f in ents.iterdir():
        if f.name!='r.2.4.mca':assert f.read_bytes()==payload[f.name]
    (bfolder/'r.2.4.mca').write_bytes(mural.entity_bytes())
    for d in plan['tablets']+plan.get('panels',[]):
        check()
        for k in range(d['tiles']):
            i=d['first']+k
            tag=board_tag(d,k,pixels[i-FIRST])
            path=folder/f'map_{i}.dat'
            if not path.exists():tag.save(path)
            assert nb.load(path)==tag
    for (rx,rz),v in banks.items():
        check()
        key=f'r.{rx}.{rz}.mca';volume=ents/key
        check_volume(rx,rz,payload[key],v)
        new=out/(key+'.stage')
        new.write_bytes(payload[key])
        assert new.read_bytes()==payload[key]
        check()
        new.replace(volume) if new.resolve().drive==volume.resolve().drive else shutil.copyfile(new,volume)
        check_volume(rx,rz,volume.read_bytes(),v)
    encode(dict(map=I(plan['last']))).save(count)
    assert int(nb.load(count)['data']['map'])==plan['last']
    assert set(folder.glob('map_*.dat'))=={folder/f'map_{i}.dat'for i in range(plan['last']+1)}
    text='\n'.join(' '.join(map(str,x)) for x in record)+'\n'
    (out/'coordinates.txt').write_text(text,'ascii')
    report=dict(regions=len(banks),chunks=sum(map(len,banks.values())),uniqueUUID=len(uuids),maps=plan['last']+1,wall=108,panels=plan['passed'],frames=plan['frames'],sha=plan['pixelSha256'],remainingSigns=len(plan['retained']),supports=len(record),dial=plan.get('dial'),guardians=plan.get('guardians'),shrines=plan.get('shrines'),copper=plan.get('copper'),amaranth=plan.get('amaranth'),bookcases=plan.get('bookcases'),streetscape=plan.get('streetscape'),letterFrames=plan.get('letterFrames',plan['frames']))
    print(report)
    dump(out/'installed.json',report)
if __name__=='__main__' and sys.argv[1]=='install':install(sys.argv[2])
