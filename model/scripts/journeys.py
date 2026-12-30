"""岸与船的坐标分开列示，列出可独立检索的原版命令及船心折点。"""
import re,json,sys,collections,csv,io
from edition import base,tmp,write,guard
def save(n,title):
    guard()
    root=base/'output'/title
    src=root/'导览/舆图.js'
    data=json.loads(src.read_text('utf8').removeprefix('window.GARDEN=').strip()[:-1])
    rows=data['routes']
    near=json.loads((root/'校核资料/shortlegs.json').read_text('utf-8-sig'))['routes']
    assert len(rows)==len({q['name']for q in rows})==14+len(near)
    assert [q['name']for q in rows[14:]]==[q['name']for q in near]
    table=io.StringIO()
    dest=csv.writer(table,lineterminator='\n')
    dest.writerow(['航标号','分组','组内号','线路名','约长（格）','水程图','近处航标','到岸或水程说明','放船点指令','放船方向','放船脚点 X Y Z','瞄准水格 X Y Z','接入船心 X Z','航线船心折点 X Z（依次直连）','停望点 X Z','末段慢靠船心 X Z','上岸脚点 X Y Z','靠岸处指令','上岸路径 X Y Z','放船提示','离船或停望提示','原册与推定','说明'])
    def feet(a):return ' '.join(str(i)for i in a)if a else ''
    def xz(pts,offset=0):return ' → '.join(f'{x+offset:g} {z+offset:g}'for x,y,z in pts)
    for i,p in enumerate(rows,1):
        guard()
        assert p['no']==i
        a=p.get('launch')or p.get('land')or {}
        leg=p.get('leg',i)
        group='近岸'if p.get('branch')else '接航'if p.get('transit')else '园内'
        start='返程'if a.get('at')=='end'else '起点'if a else ''
        d=p.get('landing')or {}
        h=.5 if group=='园内'else 0
        dest.writerow([i,group,leg,p['name'],p['length'],p['map'],p['light'],p['cmd'],p.get('launchCmd',p['cmd']if p.get('land')else ''),start,feet(a.get('feet')),feet(a.get('water')),xz(a.get('run',[])),xz(p['points'],h),'、'.join(f'{name} {x+h:g} {z+h:g}'for name,x,y,z in p['stops']),xz(d.get('approach',[])),feet(d.get('feet')),p.get('landingCmd',''),' → '.join(feet(t)for t in d.get('walk',[])),a.get('note',''),d.get('note',''),'　'.join(p.get('refs',[])),p['intro']])
    assert len(table.getvalue().splitlines())==len(rows)+1
    write(root/'校核资料'/'舟游水程.csv',table.getvalue())
    print(len(rows),'routes',sum(len(q['points'])for q in rows),'nodes')
if __name__=='__main__':save(*sys.argv[1:])
