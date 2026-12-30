"""R206 第42景西北垣外六方亭。样1702北幅的两组露石与土肩。
只取亭东北的干岸，河槽、圆光门、北墙脚和南石磴均在落格以外。
"""
PANES = [('north', '西北垣外六方亭', 2098, 504)]
GRASS = 'grass_block[snowy=false]'

# 逐行向东。起、讫都是 Y-66，字母为土肩(a=0)，数字为石冠，点为留空。
# 第一带北高南收，第二带斜搭东肩。中缝原草、蕨及坡口不填。
PROFILE = (
    (498, 2097, '1111', 'cccd'),
    (499, 2093, '011111.111', 'ccdded.ddd'),
    (500, 2090, '11112222..22222', 'ccd44564..45654'),
    (501, 2088, '1112222233..3333', 'ccd4456755..5766'),
    (502, 2086, '1111222222333333333', 'ccd4556778765566754'),
    (503, 2086, '22112222222333333', 'ddee5677886566554'),
    (504, 2086, '32222222222333.....3344433', 'ee556776ffffee.....e5555ee'),
    (505, 2088, '22222222223...4444444', 'e5555ffedde...5556765'),
    (506, 2090, '22........34444444', 'd4........e5567766'),
    (507, 2099, '33334444', 'e5567765'),
    (508, 2099, '3333344', '4567755'),
    (509, 2099, '2..3333', '4..5544'),
    (510, 2102, '33', 'ee'),
)

def plan():
    out = {}
    beds = ('tuff','andesite','stone','andesite','tuff','stone','andesite')
    for z,x0,root,crest in PROFILE:
        assert len(root)==len(crest)
        for i,(lo,hi) in enumerate(zip(root,crest)):
            if lo=='.':
                assert hi=='.'
                continue
            x=x0+i
            turf=hi.isalpha()
            toe=66+int(lo)
            top=66+(ord(hi)-ord('a') if turf else int(hi))
            assert toe<top
            for y in range(toe,top+1):
                if turf or y<top-2:
                    block=GRASS if y==top else 'dirt'
                else:
                    layer=(y+(x+z//2)//4+z//3)%len(beds)
                    block=beds[layer]
                    if y==top and (x+3*z+y)%11==5:
                        block='mossy_cobblestone'
                    elif y==top-1 and (x-2*z)%13==3:
                        block='cobblestone'
                out[x,y,z]=(GRASS if y==toe else 'air',block)
    return out


def apply(A, low, book=None, ox=0, oz=0, *, resolve=None):
    if resolve is None:
        from blockstates import sid as resolve
    delta = []
    for (x,y,z), (before,after) in plan().items():
        if not (0 <= z-oz < A.shape[0] and 0 <= y-low < A.shape[1] and 0 <= x-ox < A.shape[2]):
            raise IndexError((x,y,z))
        old = int(A[z-oz,y-low,x-ox])
        new = int(resolve(after))
        if old == new:
            continue
        if old != resolve(before):
            raise ValueError(('垣外亭东北山石原态不符', x,y,z,old,before))
        delta.append([x,y,z,old,new])
    for x,y,z,_,new in delta:
        A[z-oz,y-low,x-ox] = new
    if book is not None:
        book.extend(delta)
    return len(delta)
