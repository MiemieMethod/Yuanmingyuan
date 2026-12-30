"""兰亭与南院。日、暮和纯方块三组照片使用相同的相机，地图北朝上，按格正射。"""
from lanplate import work,ROOT,CACHE,save,check
from view import render
from PIL import Image
import os,sys,json
def main():
    specs=json.loads((ROOT/'data/lan48/spots.json').read_text('utf8'))
    poses={t[0]:t for t in specs}
    frames=[]
    def add(k,e,g,fov,cmd,title,note):
        frames.append(dict(key=k,eye=e,aim=g,fov=fov,title=title,note=note,cmd='/function '+cmd))
    def at(k,fov):
        _,title,(x,y,z),a,note=poses[k]
        if type(a)==int:
            a=dict(spring=[1735.55,69.74,1280.2],ridge=[1726.5,69.39,1276.5],cave=[1722.1,70.29,1288.8],inlet=[1728.83,69.65,1293.14],east=[1727.5,70.46,1303.15],first=[1723.55,70,1304.2],middle=[1725.1,70.4,1297.7],head=[1718.94,70.34,1296.12],west=[1718.54,69.69,1302.12],south=[1727.7,70.36,1307.35],outlet=[1731.1,70.02,1310.4])[k]
        add(k,[x+.5,y+1.62,z+.5],a,fov,'ylan:at/'+k,title,note)
    add('garden',[1747.5,85.5,1322.5],[1724.5,76.7,1300.5],76,'ymy:lan','八方重檐','从东南上空看。近处东汊让开山石，西汊入洞。看下檐八面出挑，再转到亭里看八根石柱。')
    add('bank',[1716.5,70.62,1326.5],[1724.5,77.10,1300.5],77,'ywalk:go/183','亭前回望','由南路向东北看，上下两重八角攒尖收在同一根轴上。此处也是去南院的起点。')
    for k,fov in [('spring',92),('ridge',84),('cave',90),('back',90),('front',85),('seat',97),('inlet',82),('east',91),('first',87),('middle',93),('head',88),('west',88),('south',95),('outlet',86)]:at(k,fov)
    add('inside',[1724.5,71.74,1304.35],[1724.5,72.6,1294.5],83,'ylan:at/south','隔曲看屏','近南沿回望屏和床。地面绕着白石舌折返，低栏、板色和灯位为推拟。')
    add('cross',[1712.5,75.62,1331.5],[1715.5,68.7,1342.5],78,'ywalk:go/183','隔水过桥','两桥之间踏上土埂，西转再向南。下游水系由地盘定走向，桥身和岸阶按游戏高差拟补。')
    add('yard',[1749.5,99.5,1439.5],[1719.5,71,1411.5],76,'ywalk:go/184','隔水另院','东南鸟瞰。北房与两厢相对，西厢开间供穿行。图档未能确认这就是乾隆六十年添建的三间殿。')
    add('hall',[1704.5,71.62,1416.5],[1720.5,71.6,1416.5],90,'ywalk:go/184','西厢明间','由夹径穿过西厢到院心。门扇、窗格与木地面按邻近住屋推拟。')
    add('axis',[1720.5,70.62,1423.5],[1720.5,74.15,1400.5],85,'ywalk:go/184','南阶向北','三间北房在对面，两侧为东西厢房。两厢间距按地盘估算，南院在索引中仍列为概括。')
    add('pair',[1819.5,165,1387.5],[1715.5,70.5,1355.5],65,'ywalk:go/885','山水之间','近看南院，远看曲水和石洞。两条路线走同一片地表，合计二百九十二步。')
    small='-p' in sys.argv
    keys=[t for t in sys.argv[1:]if t!='-p']
    root=work/('sample' if small else 'album');root.mkdir(exist_ok=True)
    os.environ['YMY_VIEW_DLL']='ray_copper47.dll'
    for mode in (['day']if small else['day','eve','block']):
        os.environ['YMY_ENTITIES']='0' if mode=='block'else '1'
        for row in frames:
            k=row['key']
            if keys and k not in keys:continue
            check()
            dest=root/(k+'-'+mode+'.webp')
            if k in ('front','inside','hall','axis','garden'):sun=(.72,.98,.52)
            elif k in ('back','ridge','cave'):sun=(-.55,.91,-.72)
            else:sun=(-.45,.86,.68)
            render(dest,row['eye'],row['aim'],600 if small else 1650,400 if small else 1100,ss=1 if small else 2,fov=row['fov'],sun=sun,
                 radius=334 if k=='pair'else 245 if k in ('pair','garden','bank','yard')else 125,threads=7,folder=CACHE/('grid'if mode=='block'else'lettergrid'),night=.63 if mode=='eve'else 0)
            if mode=='day' and not small:
                im=Image.open(dest);im.thumbnail((300,200));im.save(root/(k+'-tiny.webp'),quality=89)
            print(mode,k,dest.stat().st_size,flush=True)
    if not keys:
        save(work/('sample.json' if small else 'album.json'),frames)
        assert len(list(root.glob('*.webp')))==len(frames)*(1 if small else 4)
        print('PASS matched views',len(frames))
    if small or keys:return
    out=[]
    for num,(x,z,w,h)in enumerate([(1698,1262,62,74),(1666,1315,84,120)]):
        check()
        dest=work/('walk%d.webp'%num)
        g=[x+w*.5,69,z+h*.5]
        eye=[g[0],144,g[2]+.0001]
        render(dest,eye,g,w=w*15,h=h*15,ss=2,ortho=w,sun=(-.48,1,-.56),fog=0,radius=120,threads=7,folder=CACHE/'grid')
        out.append([x,z,w,h])
    save(work/'plans.json',out)
if __name__=='__main__':main()
