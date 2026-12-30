"""对照资料571，坐标系为旧照选区1036×1040像素。手取21条水平线，受网点和暗影影响，表内只计轮廓差。"""
from lionlens import *
trace=np.array([[80,508,625],[110,456,663],[160,427,699],[205,405,726],[236,403,711],[265,390,727],[292,388,732],[321,390,676],[354,384,687],[382,377,663],[410,355,671],[444,318,696],[480,309,702],[527,295,712],[553,273,703],[571,274,687],[599,250,705],[627,232,714],[661,225,714],[691,223,734],[721,225,780]],int)
def cmp(g):
    a=mesh(g,0);lens=relic()
    rgba,ids=shoot(a,lens,1036,1040)
    inf=[]
    for y,l,r in trace:
        u,v=np.where(ids[y]>=0)[0][[0,-1]]
        G=[g['rows'][ids[y,x]][1]for x in [u,v]]
        inf.append([int(y),int(u-l),int(v-r),*G])
    return inf
if __name__=='__main__':
    g=json.loads(model.read_text('utf8'));inf=cmp(g)
    def stats(a):
        return np.round([np.abs(a).mean(),np.abs(a).max(),np.sqrt((a*a).mean())],2)
    print('mean/max/rms of edges',stats(np.array(inf)[:,1:3]))
    if 'full' in sys.argv:
        for row in inf:print(*row)
        print('features',[(name,[round(z) for z in projection(relic(),[v])[0]])for name,v in g['features'][0].items()])
    for d in sorted((ROOT/'tmp/lionprep').glob('draft*/test.webp')):
        a=abs(np.asarray(Image.open(d))-[245,242,230]).sum(2)>100
        print(d.parent.name,stats(np.array([np.where(a[y])[0][[0,-1]]-[l,r]for y,l,r in trace])))
