"""落脚、瞄准点和两塔的可见性。石砌体测固定遮挡，开闭水束的可见性另作像素检查。"""
from spires import *
from volume import Volume
import hunteyes
bounds=[4108,61,607,4301,108,680]
def eyes(v,debug=False):
    hunteyes.bounds=bounds
    src=json.loads((reference/'spots.json').read_text('utf8'))
    spots=hunteyes.rows(v,src,debug)
    for i,t in enumerate(spots):
        t['group']='w' if i<8 else 'e'
        t['cmd']='/function yspire:at/'+t['key']
        assert t['key'][0]==t['group']
        assert np.linalg.norm(V(t['foot'])-anchors[6*(i>=8)])<45
    return spots
if __name__=='__main__':
    spots=eyes(Volume(*bounds),'test'in sys.argv)
    if 'test' not in sys.argv:
        save(work/'sightlines.json',spots)
        print('PASS spire eyes',len(spots),min(q['clear']for q in spots))
