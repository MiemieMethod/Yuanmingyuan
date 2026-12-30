"""合装逐格步行图、景证与起点指令，核对游戏和网页的端点。"""
from walkroute import guard,read,AUDIT,WORLD,ROOT,v,DEST
from pathlib import Path
import shutil,json,sys,re
js=lambda a:json.dumps(a,ensure_ascii=False,separators=(',',':'))
def write(dst,txt):
    guard()
    dst.write_text(txt,encoding='utf8',newline='\n')
def install():
    dest=ROOT/'tmp'/('guide'+v)
    web=ROOT/'web'
    data=json.loads((dest/'舆图.js').read_text('utf8').strip().removeprefix('window.GARDEN=')[:-1])
    at=dest/'atlas.js'
    atlas=at.read_text('utf8')
    rows=read(AUDIT/'walk-all.json')
    marks=read(AUDIT/'waymarks.json')
    verify=read(AUDIT/'walk-anvil.json')
    assert marks['routes']==len(rows) and verify['paths']==len(rows)*2
    funcs=WORLD/'datapacks/three_gardens/data/ywalk/functions'
    which={}
    for j,r in enumerate(rows,1):
        assert r['no']==j and len(r['paths'][0])==r['steps']+1
        for i,num in enumerate(r['ids']):
            p=data['objects'][num-1]
            key=str(j*2-1+i)
            assert num==p['id'] and p['place'] and p['photo'] and (dest/'地物'/p['photo']).is_file()
            for src,page,quote in p['refs']:
                assert data['works'][src]['no']==src
            assert (funcs/f'go/{key}.mcfunction').is_file()
            prog=(funcs/f'begin/{key}.mcfunction').read_text('utf8')
            x,y,z=r['paths'][i][0]
            assert prog.startswith(f'tp @s {x+.5} {y} {z+.5} ') and r['tips'][i] in prog
            entry=[j,i,r['name'],r['ends'][1-i],key]
            if i==0 or r['ids'][0]!=num:which.setdefault(num,[]).append(entry)
    html=(web/'步行图.html').read_text('utf8')
    assert html.count('__TRACKS__')==1
    write(dest/'三园步行.html',html.replace('__TRACKS__',js(rows).replace('</','<\\/')))
    first=(web/'三段步行.html').read_text('utf8')
    for tag in re.findall(r'"((?:地物|匾额|图册)/[^"]+)"',first):
        assert (dest/(tag+'.webp')).is_file(),tag
    write(dest/'三段步行.html',first.replace('<h1>三段步行</h1>','<h1>三段步行</h1><a href="三园步行.html">全部步行路线 ↗</a>'))
    other=(web/'存疑八景.html').read_text('utf8')
    cases=json.loads(other.split('const cases=')[1].split(';\n')[0])
    assert len(cases)==8
    for c in cases:
        assert data['pts'][c['no']-1]['no']==c['no']
        for item in c['sources']:assert data['works'][item['id']]['no']==item['id']
    write(dest/'存疑八景.html',other)
    token='function objectCard(){'
    attach="""function stepLinks(o){
 return (WalkMarks[o.id]||[]).map(([n,d,t,b,k])=>`<div class="actionline"><a class="open-book" href="三园步行.html#${n}${d?'-back':''}">步行 · ${safe(t)} → ${safe(b)} ↗</a>${cmd('/function ywalk:go/'+k,'复制出发指令')}</div>`).join('')
}
"""
    if 'const WalkMarks=' not in atlas:
        assert atlas.count(token)==1 and atlas.count('${position}${explanation}')==1
        atlas=atlas.replace(token,'const WalkMarks='+js(which)+';\n'+attach+token)
        atlas=atlas.replace('${position}${explanation}','${position}${explanation}${stepLinks(q)}')
        marker='<h3>从旧图查找</h3>'
        assert atlas.count(marker)==1
        insert="""<h3>跟随路标步行</h3>
 <p><a href="三园步行.html">逐格看 __N__ 段双向路线 ↗</a>　<a href="三段步行.html">桥头和洞门详记 ↗</a>　<a href="存疑八景.html">存疑八景 ↗</a></p>
 <p>点选地名可查图证，点起点传送出发。跟随金点和青色箭头前行，见到绿柱即到达。全程不必跳跃。每次点亮三分钟，仅本人可见。</p>
 ${cmd('/function ywalk:menu','选一段步行','primary')} ${cmd('/function ywalk:stop','收起路标')}
 """
        atlas=atlas.replace(marker,insert.replace('__N__',str(len(rows)))+marker)
        write(at,atlas)
    else:assert 'const WalkMarks='+js(which)+';'in atlas
    intro=dest/'三园漫游.html'
    page=intro.read_text('utf8')
    before='<button id="manual">'
    if 'href="三园步行.html"' not in page:
        assert page.count(before)==1
        page=page.replace(before,'<a class="on-foot" href="三园步行.html">步行</a> '+before)
        write(intro,page)
        css=dest/'atlas.css'
        write(css,css.read_text('utf8')+'\n.on-foot{display:inline-flex;align-items:center;align-self:center;color:inherit;text-decoration:none;padding:5px 8px;font-weight:600;white-space:nowrap;font-size:14px}.on-foot:hover{text-decoration:underline}@media(max-width:1170px){.tools a.on-foot{display:none}}\n')
    print(len(rows),'links',sum(map(len,which.values())),len(which),'locations',len(cases),'uncertain scenes')
if __name__=='__main__':install()
