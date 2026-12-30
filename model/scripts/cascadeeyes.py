"""落脚、瞄准点和七级水帘的可见性。石砌体测固定遮挡，开闭水束的可见性另作像素检查。"""
from cascade import *
from volume import Volume
import hunteyes
bounds=[4165,61,594,4246,112,656]
def eyes(v,debug=False):
    hunteyes.bounds=bounds
    src=json.loads((reference/'spots.json').read_text('utf8'))
    spots=hunteyes.rows(v,src,debug)
    for i,t in enumerate(spots):
        t['group']='wall'if i<5 else 'pillars' if i<10 else 'tiers'
        t['cmd']='/function ycascade:at/'+t['key']
        assert np.linalg.norm(V(t['foot'])-origin)<58
    return spots
if __name__=='__main__':
    spots=eyes(Volume(*bounds),'test'in sys.argv)
    if 'test' not in sys.argv:
        save(work/'sightlines.json',spots)
        print('PASS cascade eyes',len(spots),min(q['clear']for q in spots))
