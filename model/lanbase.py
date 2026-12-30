"""总装保留四枚石钮，Java 版用两份题拓逐面复原。"""
from featherbase import ROOT,CACHE,LOW,load_region,string,NAME,sid,zlib,check,save
def cells():
    return [(1724,74,1294)]+[(a,71,1292)for a in range(1723,1726)]
def prepare():
    check()
    folder=CACHE/'lettergrid'
    a=load_region(3,2,folder).copy()
    master=load_region(3,2,CACHE/'grid')
    log=[]
    for x,y,z in cells():
        p=z%512,y-LOW,x%512
        assert NAME[master[p]]=='stone_button' and a[p]in(master[p],sid('air'))
        log.append([x,y,z,string(master[p]),'air'])
        a[p]=sid('air')
    for y in range(71,75):
        for x in range(1723,1726):
            for z in range(1292,1295):
                p=z%512,y-LOW,x%512
                assert NAME[a[p]]==('air' if z!=1293 else 'polished_diorite'if y==71 else 'smooth_stone'),(x,y,z,string(a[p]))
    tmp=folder/'lan48.tmp'
    tmp.write_bytes(zlib.compress(a.tobytes(),1))
    assert zlib.decompress(tmp.read_bytes())==a.tobytes()
    check();tmp.replace(folder/'3-2.deflate')
    work=ROOT/'tmp'/('audit'+CACHE.name[5:])/'lan'
    work.mkdir(parents=True,exist_ok=True)
    save(work/'换格记录.json',log)
    (CACHE/'tablets'/'lan-visible').write_text('south -56, north -57','ascii')
    print('PASS 12 stelae backing blocks, 24 unobstructed tiles',len(log),flush=True)
if __name__=='__main__':prepare()
