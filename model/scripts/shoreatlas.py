"""Make the self-contained walking and river survey beside the v53 guide."""
import base64,json
from PIL import Image
from stage import ROOT,CACHE
from walkroute import AUDIT,guard,read
assert CACHE.name=='stage63', 'This study compares editions 52 and 53'
guard()
out=AUDIT/'两岸桥路'
pages={
906:('正觉寺双梯','望向转角房后的最上楼。沿西侧上楼，再从东侧下来。'),
907:('湛清轩东桥','从岛外回看东梢，木桥直跨窄水。','桥边两道细长草岸是地形生成时外扩的痕迹，暂无图证。请与第 856 线的澄心堂东木桥分辨。'),
908:('东六所后檐','相邻院墙把灰瓦院落分开。过南横门，从前房旁的夹地穿去后檐。'),
909:('藻园进水闸','沿渠看闸口。墙脚在水道边收住，低处是接入园内的进水口。'),
910:('棕亭桥入九洲','从西北岸望斜桥，过水后沿转角楼一侧折进后院。','这里是九洲清晏西北棕亭桥。曲院风荷的同名桥另记为 G304。桥孔和桩脚可在上方的“三孔”页逐格对照。'),
911:('漾月漪澜石桥','荷塘与石桥。北埂低处的路先随水转，再向桥面升起。'),
912:('转翠桥与含碧楼','桥面近水平，岸后石级沿山脚转向楼侧。'),
913:('北翼两院','从外侧看北翼屋脊与折角院墙，院内沿五间房前横穿。'),
914:('排房至福园门','从门外回望临沟短跨。进门后可沿排房看两重墙。'),
915:('夹道与西如意门','沿外墙转角回看两门之间的北岸路。'),
916:('南街过双桥','街屋、桥头和水道合看。过西桥后回头辨认两岸街面。'),
917:('田塍小亭','窄埂绕田至南桥西的小亭，亭边接荷塘。'),
918:('福海北岸折廊','从北汊外望折廊和桥头。长线沿山脚东行，终至贻兰庭。'),
919:('思永斋弧墙','鸟瞰东侧弯墙。穿墙门后，转向北面的岸路。'),
920:('万花阵东沟','木桥对着沟边墙门。出门后循岸折回北侧。'),
921:('舍卫城登垣','自城南上空北望门券与城堞。入内循踏道登上东垣。'),
922:('二仙洞南滩','从南滩隔水看双洞和洞间石鼻，石坡绕往山背。','水路登岸点在 X 2899、Y 67、Z 519。向南走 3 格到 Z 522，接本线第 5 步处。洞北与第 873 线相交。'),
923:('惠如春廊心门','临水台缘与屋廊相接，廊内居中开门，过门可至雷峰夕照。'),
924:('海晏堂北井','望向台上井栏与台下院落，三券廊往东接水车房的双梯。'),
856:('澄心堂东木桥','隔着窄水看分段桥面。这里与湛清轩东岸分属两处。','这座桥按样图分五段。第 907 线走的是湛清轩的东桥，未把五段桥式移植到那里。'),
873:('二仙洞北岸','绕过山背，沿临水横石看北岸。','本版在原线基础上延长 7 步，另增第 922 线，接入南滩。')}
full=read(AUDIT/'walk-all.json');reg=read(AUDIT/'register.json')
assert len(full)==924 and len(reg)==1456
assert full[921]['paths'][0][5]==[2899,67,522]
assert set(map(tuple,full[872]['paths'][0])) & set(map(tuple,full[921]['paths'][0]))
def encode(p,dims):
    with Image.open(p)as im:
        assert im.size==dims and im.format=='WEBP',(p,im.size,im.format)
        im.load()
    return base64.b64encode(p.read_bytes()).decode()
choices={160:[4,5,7,9],134:[6,7,11,12],487:[0,1,3,4],890:[0,2,4,5],111:[2,3,6,11]}
def select(i):
    obj=reg[i-1];assert obj['id']==i
    refs=obj['refs']
    sel=choices.get(i,range(len(refs))if len(refs)<=5 else [0,1,len(refs)-2,len(refs)-1])
    result=[refs[j]for j in sel]
    assert result and all(len(t)==3 and 0<=t[0]<898 and t[1]>=0 and t[2]for t in result)
    return {**{k:obj[k]for k in ('id','name','status')},'refs':result}
routes=[]
for n,(short,caption,*others)in pages.items():
    guard()
    r=full[n-1]
    assert r['no']==n and len(r['paths'])==2 and all(len(p)==r['steps']+1 for p in r['paths'])
    routes.append(dict(r,short=short,caption=caption,extra=''.join(others),refs=[select(k)for k in dict.fromkeys(r['ids'])]))
images={str(n):encode(out/f'实景{n}.webp',(1280,720))for n in [160,243,*pages]}
bg=encode(ROOT/'tmp/map63/形胜.webp',(5632,4096))
comp=read(ROOT/'data/relief60/bridge160_52-53.json')
beds=read(AUDIT/'检查船底-zip.json')['waterways']
template=(ROOT/'web/shoreatlas.html').read_text('utf-8')
assert template.count('__ATLAS__')==1
data=json.dumps(dict(routes=routes,images=images,bg=bg,comp=comp,beds=beds),ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
dest=out/'两岸桥路随行图.html'
guard()
dest.write_text(template.replace('__ATLAS__',data),'utf-8',newline='\n')
print('PASS shoreatlas',len(pages),len(images),sum(r['steps']for r in routes),len(beds),dest.stat().st_size)
