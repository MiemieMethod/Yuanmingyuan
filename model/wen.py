"""据文源阁残本与记载做两片木夹、绸带、外匣。分格数、函数、展书方式均为推拟。"""
from wenbase import *
from math import sin,cos,pi,radians
import uuid,numpy as np,hashlib,sys,copy
from scipy.spatial.transform import Rotation
import shipdetail as ship
palette=[
 ['dark_oak_planks','52341f'],['stripped_dark_oak_log','392417'],['spruce_planks','926238'],
 ['stripped_mangrove_log','723223'],['stripped_spruce_log','895831'],['oak_planks','bb8e53'],
 ['waxed_cut_copper','c78251'],['gold_block','d9a74c'],['raw_gold_block','c9872e'],
 ['bamboo_planks','dcb579'],['birch_planks','e8cd96'],['smooth_sandstone','f6e2b5'],['bone_block','e8d6ad'],
 ['cyan_wool','1b8187'],['red_wool','af201e'],['white_wool','ecebe0'],['gray_wool','44414a'],
 ['dark_prismarine','184947'],['red_terracotta','85271c'],['light_blue_terracotta','7a9baf'],['polished_blackstone','322939'],
 ['black_terracotta','2a1715'],['polished_andesite','817874'],['white_terracotta','eac6a4'],['smooth_quartz','fff2d0'],
 ['stripped_jungle_log','ac6941'],['stripped_oak_log','b68044'],['stripped_birch_log','dcbc88'],['ochre_froglight','ffe3a9']]
groups=['背板与边梃','层板与线脚','书匣','函签与匣缝','楠木夹片','书衣','纸叶','绸带','案上摊卷','签条','砚与笔','木案','照明与笔筒']
import wenbronze
palette+=wenbronze.metal
groups+=wenbronze.fields
identity=[0.,0.,0.,1.]
ns='ymy_wen46'
advance=.41
def ident(i):return uuid.uuid5(uuid.NAMESPACE_URL,'ymy:wen:46:'+str(i))
def tidy(a):return [round(float(x),8)for x in a]
def assemble():
    seats=shelves();tables=desks()
    anchors=[a['anchor']for a in seats]+[a['center']for a in tables]+[[1478.5,72.,741.]]
    out=[];strokes=[]
    def box(g,m,x,y,z,sx,sy,sz,slide=False,A=0,B=0):
        assert min(sx,sy,sz)>.0003
        if A==0 and B==0:
            p=tidy([x*orient-sx/2,y-sy/2,z-sz/2]);q=identity
        else:
            assert orient==1
            M=Rotation.from_euler('yz',[A,B],degrees=True)
            p=tidy(np.array([x,y,z])-M.apply([sx*.5,sy*.5,sz*.5]))
            q=tidy(M.as_quat())
        if slide:strokes.append(len(out))
        out.append([i,g,m,p,[sx,sy,sz],q])
    def pack(d,h,z,dep,spin=False):
        # 书衣宽长比取残本图约 0.64。架上册脊朝侧面，露出书口。上下夹板与缚带为一件。
        hue=13+dep;silk=17+dep
        def leaf(g,m,x,y,b,w,t,l):
            if spin:box(g,m,d+b,h+y,z-x,l,t,w)
            else:box(g,m,d+x,h+y,z+b,w,t,l,True)
        # 木片上下各一。书口的绢皮压住纸边，背脊窄边另色。
        leaf(4,26,0,.025,0,.788,.05,.516)
        for j in range(4):
            u=.05+.12*j
            leaf(5,hue,.002,u+.007,0,.766,.014,.487)
            leaf(6,11 if j%2 else 12,-.008,u+.061,.002,.74,.094,.458)
            leaf(5,hue,0,u+.113,.001,.766,.014,.488)
        leaf(5,silk,-.007,.29,-.236,.756,.478,.02)
        leaf(4,26,0,.555,0,.788,.05,.516)
        # 横向两道绸带。底面包过木片下缘，束的方向与结法没有原样可核。
        for x in (-.205,.205):
            leaf(7,hue,x,.584,0,.061,.008,.528)
            for side in (-1,1):leaf(7,hue,x,.291,.262*side,.061,.582,.008)
            leaf(7,hue,x,.004,0,.061,.008,.53)
        leaf(7,silk,.205,.598,.052,.093,.022,.063)
        leaf(7,hue,.207,.594,.123,.05,.014,.095)
        leaf(9,10,-.004,.584,.112,.23,.008,.071)
    for i,r in enumerate(seats):
        if i%10==0:check()
        orient=r['face'];dep=r['dep']
        first=len(out);k0=len(strokes)
        # 三列，开格尺寸由通道和函匣比例估算。仅把有据的架数列入计数。
        box(0,1,-.466,3.227,0,.058,2.454,1.974)
        for z in (-.964,-.321,.321,.964):
            box(0,0,.03,3.205,z,.926,2.41,.062)
        for y in (2.057,2.817,3.577,4.337):
            box(1,0,.018,y,0,.94,.114,1.984)
            box(1,2,.492,y+.009,0,.014,.023,1.988)
        box(1,3,0,4.416,0,.997,.045,1.992)
        box(1,5,0,4.448,0,.981,.022,1.981)
        # 陈设只揭下一格，余匣合盖。匣上留素签，避免给书目强排架次。
        for j in range(3):
            y=2.114+.76*j
            for a in (-1,0,1):
                z=.643*a
                if j==0 and a==0:continue
                tone=4 if (i+a*2+j)%3 else 2
                box(2,tone,-.001,y+.306,z,.848,.612,.555)
                box(3,1,.425,y+.543,z,.005,.014,.551)
                box(3,17+dep,.432,y+.282,z,.018,.388,.126)
                box(3,10,.443,y+.282,z,.006,.337,.075)
        pack(.025,2.114,0,dep)
        r.update(first=first,last=len(out),pull=strokes[k0:],amount=advance,axis=[orient,0,0])
    for j,t in enumerate(tables):
        orient=1;i=len(seats)+j
        t['first']=len(out);pack(0,0,0,t['dep'],True);t['last']=len(out)

    i=len(seats)+len(tables);orient=1;tabletop=len(out)
    # 翘头长案。原先仅用五格长的木座定位。此处按文书陈设配腿枨与两端低翘头。
    box(11,3,0,-.051,0,4.96,.102,1.974)
    box(11,0,0,-.138,0,4.87,.073,1.92)
    for s in (-1,1):
        box(11,3,2.436*s,.049,0,.083,.098,1.956)
        box(11,2,2.422*s,.111,0,.105,.028,1.967)
        box(11,0,0,-.242,s*.79,4.354,.175,.11)
        box(11,4,0,-.317,s*.852,4.335,.029,.019)
        box(11,0,2.137*s,-.218,0,.12,.115,1.568)
        box(11,3,2.137*s,-.756,0,.105,.083,1.574)
        for t in (-1,1):
            box(11,0,2.137*s,-.572,.787*t,.172,.856,.164)
            box(11,3,2.137*s,-.908,.787*t,.197,.183,.193)
            box(11,5,2.137*s,-.822,.787*t,.205,.022,.196)
            box(11,3,1.981*s,-.375,.787*t,.194,.101,.092)
    # 几上小灯和笔筒仅作游览陈设。光照由同格不可见光源提供。
    lx,lz=-2.09,.432
    for y,w,h,m in [(.03,.438,.06,0),(.081,.37,.045,2),(.113,.32,.025,7),(.17,.12,.097,0),(.231,.347,.043,3),(.412,.298,.337,28),(.594,.364,.045,0),(.63,.287,.031,3),(.661,.102,.04,7)]:
        box(12,m,lx,y,lz,w,h,w)
    for s in (-1,1):
        box(12,3,lx,.414,lz+.156*s,.303,.015,.011)
        box(12,3,lx+.156*s,.414,lz,.011,.015,.303)
        for t in (-1,1):box(12,0,lx+.151*s,.41,lz+.151*t,.035,.345,.035)
    px,pz=1.914,.441
    for u in range(2):
        for y,w,h,m in [(.019,.351,.038,0),(.20,.316,.349,4),(.366,.329,.021,7),(.397,.337,.046,3),(.428,.319,.021,0)]:
            box(12,m,px,y,pz,w if u else w*.72,h-.0009*u,w*.72 if u else w)
    for j,(a,v,k)in enumerate([(-13,-.079,.815),(6,.013,.96),(19,.078,.793),(-4,-.044,.854)]):
        # 按同一轴向将笔杆、箍口与笔头接起。
        x=px+(.048-j*.025);c=cos(radians(a));s=sin(radians(a))
        for h,d,w,m in [((k+.354)*.5,k-.354,.03,26 if j%2 else 0),(k+.019,.046,.038,21),(k+.076,.076,.026,10),(k+.123,.035,.014,21)]:
            box(12,m,x-(h-.354)*s,.354+(h-.354)*c,pz+v,w,d,w,B=a)
    # 明间朝南设座。左手一册闭合，右手一册展读。书签仅读现有墨迹。
    def ondesk(g,m,c,d,u,y,v,w,t,l,b=0):
        angle=radians(d)
        box(g,m,c[0]+u*cos(angle)+v*sin(angle),y,c[1]-u*sin(angle)+v*cos(angle),w,t,l,A=d,B=b)
    lid=(.914,-.198);deg=6.5
    def close(g,m,u,y,v,w,t,l):
        ondesk(g,m,lid,deg,u,y,v,w,t,l)
    close(5,18,0,.009,0,.55,.018,.86)
    close(6,12,0,.071,0,.526,.106,.837)
    for j in range(4):close(6,10,0,.036+.023*j,0,.532,.004,.839)
    close(5,18,-.269,.07,0,.023,.12,.856)
    close(5,14,0,.13,0,.55,.018,.86)
    trace=json.loads((reference/'marks.json').read_text('utf8'))
    for label in trace['refs']:
        assert hashlib.sha256((reference/(label['key']+'.png')).read_bytes()).hexdigest()==label['sha']
    def inked(which,wide,tall,startX,startZ,fn):
        m=trace[which];ny,nx=m['shape']
        grid=np.zeros((ny,nx),'u1')
        for x,y,X,Y,pigment in m['tiles']:
            grid[y:Y,x:X]=pigment
            fn(startX-(x+X)*wide/(nx*2),startZ-(y+Y)*tall/(ny*2),(X-x)*wide/nx,(Y-y)*tall/ny,pigment)
        assert hashlib.sha256(grid.tobytes()).hexdigest()==m['sha']
    inked('caption',.55*118/480,.86*570/750,.275-.55*3/480,.43-.86*6/750,lambda u,v,w,h,m:close(9,21,u,.1404,v,w,.0032,h))
    # 纸面栏线示意。书影残存的印边与墨迹另取一小块投影。
    book=(-.294,-.045);deg2=-4.5
    def spread(m,u,y,v,w,t,l,b=0):ondesk(8,m,book,deg2,u,y,v,w,t,l,b)
    spread(18,0,.009,0,1.083,.018,.86)
    spread(14,0,.059,0,.028,.092,.854)
    for turn in (-1,1):
        center=turn*.274
        spread(12,center,.06,0,.516,.084,.826)
        for j in range(3):spread(10,center,.039+.024*j,0,.521,.004,.833)
        spread(24,center,.109,0,.525,.014,.841)
        for side in (-1,1):
            spread(18,center,.1164,side*.333,.413,.0016,.005)
            spread(18,center+side*.206,.1165,0,.004,.0018,.666)
        for j in range(-3,4):spread(23,center+j*.0515,.1161,0,.002,.0012,.664)
        spread(18,turn*.043,.1167,0,.002,.002,.777)
    # 印色和压在印上的墨色按书影共同量读，不补字。
    inked('seal',.255,.255,.474,.271,lambda u,v,w,h,m:spread(14 if m==1 else 21,u,.1179,v,w,.0044,h))
    # 笔、砚、搁笔，依阅书陈设补配。
    box(10,20,-1.43,.034,-.43,.45,.068,.61)
    box(10,21,-1.43,.07,-.43,.352,.005,.456)
    for v in (-1,1):
        box(10,20,-1.43+.204*v,.083,-.43,.043,.033,.61)
        box(10,20,-1.43,.085,-.43+.284*v,.37,.037,.04)
    box(10,22,-1.42,.074,-.237,.315,.008,.069)
    base=(-1.356,.257)
    for u in (-.17,.17):
        ondesk(10,16,base,-11,u,.032,0,.053,.064,.203)
        for sign in (-1,1):ondesk(10,17,base,-11,u,.079,.075*sign,.053,.031,.044)
    for x,l,w,m in [(-.085,.723,.034,26),(.253,.07,.04,21),(.343,.116,.032,11),(.421,.063,.016,21)]:
        ondesk(10,m,base,-11,x,.081,0,l,w,w)
    ornament=wenbronze.add(out,anchors)
    return dict(anchors=anchors,groups=groups,rows=out,colors=palette,seats=seats,tables=tables,tabletop=tabletop,ornament=ornament,slide=strokes,bounds=[1452,68,731,1502,96,778])
def measure(g):
    lines=[]
    for j,(i,layer,m,p,s,q) in enumerate(g['rows']):
        corners=ship.corner(p,s,q)
        lines.append(' '.join([str(ident(j)),'minecraft:'+palette[m][0],*[str(z)for z in g['anchors'][i]],'0',*(f'{t:.8f}'for t in corners.ravel())]))
    return '\n'.join(lines)+'\n'
def pose(g,picks,d):
    h=copy.deepcopy(g)
    for no in picks:
        r=h['seats'][no-1]
        assert r['no']==no
        for j in r['pull']:h['rows'][j][3][0]=round(h['rows'][j][3][0]+r['face']*d*advance,8)
    return h
def main():
    check()
    g=assemble()
    assert len(g['seats'])==103 and len(g['anchors'])==120
    save(model,g)
    proofile.write_text(measure(g),'ascii',newline='\n')
    see=[1,5,11,15,19,28,41,57,67,80,88,94]
    save(wdir/'draw1.json',pose(g,see,1.))
    print('PASS Wenyuan',len(g['rows']),len(g['slide']),len(g['seats'][0]['pull']),g['ornament'][0]['first']-g['tabletop'],Counter(r[0]for r in g['rows']).most_common(2))
if __name__=='__main__':main()
