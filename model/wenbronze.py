"""月台铜器。资料152第100页载铜鼎、铜鹿各一对，P101复原图仅参台前相对尺度。细部为推拟。"""
import numpy as np
from math import atan2,cos,sin,pi,tan
from scipy.spatial.transform import Rotation as R
metal=[['waxed_oxidized_copper','438778'],['waxed_weathered_copper','659273'],
       ['waxed_weathered_cut_copper','6e9476'],['waxed_oxidized_cut_copper','458779'],
       ['dark_prismarine','224a40'],['prismarine_bricks','68b097'],['waxed_exposed_copper','95755b'],
       ['polished_blackstone','352e2d'],['warped_planks','28695d'],['waxed_exposed_cut_copper','b18b67']]
fields=['鼎足','鼎腹','耳与口沿','鼎纹','铜鹿身','鹿蹄足','昂首','鹿角','鹿纹']
def tidy(p):return [round(float(i),8)for i in p]
def mky(y):return R.from_rotvec([0,y,0])
def add(out,anchors):
    groups=[]
    for index,(x,z)in enumerate([(1468,765),(1484,765),(1468,771),(1484,771)]):
        start=len(out);base=len(anchors)
        anchors.append([x+.5,72.,z+.5])
        ori=1 if index%2==0 else -1
        S=np.diag([ori,1.,1.])
        def box(l,c,p,s,r=None):
            A=(np.eye(3)if r is None else r.as_matrix())
            B=S@A@S
            assert min(s)>.001
            point=S@np.array(p)-B@(np.array(s)*.5)
            out.append([base,13+l,29+c,tidy(point),tidy(s),tidy(R.from_matrix(B).as_quat())])
        def rod(l,c,p,q,w,d=None,pad=.008):
            a,b=np.array(p),np.array(q)
            vec=b-a
            length=float(np.linalg.norm(vec))
            y=vec/length
            cross=np.array([0.,0.,1.]if abs(y[2])<.92 else [1.,0.,0.])
            u=np.cross(y,cross);u/=np.linalg.norm(u)
            box(l,c,(a+b)/2,[w,length+pad,d or w],R.from_matrix(np.column_stack((u,y,np.cross(u,y)))))
        def chain(l,c,p,ds):
            for a,b,w in zip(p,p[1:],ds):
                rod(l,c,a,b,w,pad=w*.27)
        def roundbar(l,c,y,r,h,t,count,phase=0):
            for j in range(count):
                rot=mky(phase+2*pi*j/count)
                p=rot.apply([0,y,r])
                box(l,c,p,(2*(r+t/2)*tan(pi/count)+.006,h,t),rot)
        if index<2:
            # 双耳鼎，腹内留空。三足与肩饰各转一百二十度。
            for a in (0,2*pi/3,4*pi/3):
                rot=mky(a)
                for y,r,w,h,d,c in [(.065,.933,.26,.13,.335,4),(.154,.898,.306,.068,.341,0),(.222,.9,.238,.087,.27,1),
                                      (.677,.826,.261,.082,.26,0),(.818,.834,.329,.202,.31,4),
                                      (.835,.956,.234,.127,.15,1)]:
                    box(0,c,rot.apply([0,y,r]),(w,h,d),rot)
                rod(0,0,rot.apply([0,.222,.902]),rot.apply([0,.791,.809]),.197,.217)
                rod(0,1,rot.apply([0,.235,1.016]),rot.apply([0,.78,.918]),.082,.05)
            box(1,4,(0,.815,0),(1.155,.208,1.21))
            for layer,color,y,r,h,w,n in [
              (1,3,.805,.676,.156,.392,12),(1,0,.942,.86,.154,.316,16),
              (1,1,1.096,1.005,.174,.271,16),(1,0,1.356,1.072,.351,.25,16),
              (1,3,1.617,1.049,.192,.223,16),(1,4,1.762,1.026,.134,.198,16),
              (2,0,1.858,1.102,.098,.31,16),(2,1,1.933,1.11,.066,.332,16),
              (3,4,1.154,1.151,.041,.044,16),(3,4,1.55,1.147,.042,.101,16),
              (3,1,1.718,1.113,.036,.057,16)]:
                roundbar(layer,color,y,r,h,w,n)
            for j in range(12):
                rot=mky(j*pi/6)
                box(3,1,rot.apply([0,1.358,1.203]),(.083,.343,.063),rot)
                box(3,4,rot.apply([0,1.369,1.24]),(.109,.119,.048),rot)
                for side in (-1,1):
                    box(3,2,rot.apply([side*.146,1.413,1.201]),(.111,.054,.059),rot)
                    box(3,4,rot.apply([side*.191,1.341,1.209]),(.053,.142,.052),rot)
            for s in (-1,1):
                x=s*.986
                for z in (-.31,.31):
                    box(2,4,[x,1.965,z],[.249,.109,.203])
                    box(2,0,[x+s*.021,2.176,z],[.149,.396,.139])
                    box(2,1,[x+s*.035,2.342,z],[.181,.063,.157])
                box(2,0,[x+s*.03,2.423,0],[.163,.137,.776])
                box(2,1,[x+s*.03,2.504,0],[.141,.028,.693])
        else:
            # 细腿分掌、跗、膝、肩；后腿屈，前腿稍前探。两鹿各向明间微转头。
            for s in (-1,1):
                for fore in (True,False):
                    u=.306*s;v=.783 if fore else -.834
                    k=(.117 if s==1 else -.14)*(1 if fore else -.75)
                    pos=v+k-(.123 if not fore else 0.)
                    for part in (-1,1):
                        box(5,4,[u+part*.043,.071,pos+.036],[.078,.142,.248],mky(part*.085))
                    box(5,0,[u,.173,pos],[.148,.078,.163])
                    joints=[[u,.202,pos],[u,.338,pos-.053],[u,.855,v+.5*k-.105],[u,1.25,v-.145],[u,1.75,v]]
                    if not fore:joints[2][2]-=.211;joints[3][2]+=.26
                    chain(5,0,joints,[.108,.112,.153,.234 if fore else .319])
                    box(5,1,joints[2],[.151,.163,.18])
                    box(5,0,joints[3],[.19 if fore else .25,.203,.226])
                    box(4,1,[u*.918,1.692,v],[.354,.85,.493 if fore else .624],R.from_euler('x',.12 if fore else -.19))
            # 分别表示胸、腹、腰背、臀部宽度。
            for y,w,h,l,z,c,b in [(1.817,.806,.7,2.06,.03,0,.031),(1.579,.659,.338,1.46,.088,1,-.06),
              (2.126,.637,.241,2.09,-.021,1,.02),(1.88,.865,.694,.704,-.817,1,-.12),
              (1.678,.689,.556,.61,-.803,0,.08),(1.759,.737,.736,.756,.766,1,.027),
              (1.843,.565,.534,.476,1.023,0,.15),(2.154,.494,.124,2.02,-.012,2,-.02)]:
                box(4,c,[0,y,z],[w,h,l],R.from_euler('x',b))
            chain(4,0,[[0,2.048,-1.049],[.036,1.964,-1.271],[.082,1.78,-1.328],[.085,1.712,-1.331]],[.17,.197,.143])
            # 胸颈向内拧，吻部向南。肩背星点与浅色毛带仅作铸纹。
            rod(6,0,[.009,1.926,.861],[.056,2.548,1.202],.522,.602)
            rod(6,1,[.045,2.386,1.14],[.133,2.926,1.278],.362,.423)
            rod(6,4,[.009,2.009,.649],[.113,2.855,1.121],.192,.139)
            for s in (-1,1):
                for j in range(7):
                    z=-.889+.265*j
                    box(8,2,[s*(.413 if 2<=j<=5 else .458),1.867+.078*(j%2),z],[.032,.04,.049])
            pivot=np.array([.137,2.953,1.305])
            turn=mky(.34)
            def head(x,y,z):return pivot+turn.apply([x,y,z])
            def style(x,y,z,w,h,d,c,a=0):
                box(6,c,head(x,y,z),[w,h,d],turn*R.from_euler('x',a))
            style(0,0,.018,.412,.435,.523,0,.14)
            style(0,.114,.101,.384,.302,.403,1,.21)
            style(0,-.052,.313,.311,.249,.417,1,.23)
            style(0,-.08,.506,.259,.166,.202,4,.14)
            style(0,-.156,.398,.245,.092,.265,0,.121)
            style(0,-.198,.305,.263,.081,.347,1,.08)
            for s in (-1,1):
                style(s*.204,.028,.179,.057,.076,.092,4,.09)
                style(s*.23,.031,.188,.026,.05,.053,7)
                style(s*.242,.042,.199,.008,.014,.017,5)
                style(s*.197,.112,.178,.066,.041,.171,2,.18)
                style(s*.096,-.064,.598,.049,.039,.028,7)
                chain(6,0,[head(s*.109,.105,-.102),head(s*.366,.298,-.183),head(s*.491,.335,-.218)],[.13,.094])
                rod(6,4,head(s*.211,.204,-.051),head(s*.369,.294,-.136),.063,.061)
                # 角根、主枝和眉叉。前后错开使正侧面均可分辨。
                def horn(u):return [head(s*x,y,z)for x,y,z in u]
                main=horn([(.113,.173,-.041),(.191,.42,-.062),(.332,.671,-.276),(.489,.91,-.593),
                       (.513,1.184,-.742),(.473,1.403,-.694),(.442,1.533,-.624)])
                chain(7,0,main,[.094,.098,.088,.078,.069,.045])
                for i,pr in [(1,[(.259,.557,.113),(.299,.704,.181)]),(2,[(.43,.861,-.128),(.398,1.02,-.075)]),
                        (3,[(.602,1.033,-.47),(.617,1.218,-.431)]),(4,[(.68,1.326,-.816),(.761,1.449,-.765)])]:
                    chain(7,1,[main[i]]+horn(pr),[.067,.041])
                for j in (1,2,3,4):box(7,1,main[j],[.11,.094,.105],turn)
        groups.append(dict(anchor=base,first=start,last=len(out),label=['西鼎','东鼎','西鹿','东鹿'][index]))
    return groups
