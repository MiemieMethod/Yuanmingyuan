"""三园图证回查。陈列文件与卷页关系，不能据重复影像增加建筑断代权重。"""
from pathlib import Path
from collections import Counter,defaultdict
from hashlib import sha256
import csv,io,os,json,sys,zipfile
from xml.etree import ElementTree
root=Path(__file__).resolve().parents[1]
n=sys.argv[1]
work=root/'tmp'/('guide'+n)
audit=root/'tmp'/('audit'+n)
source=root/'atlas'
def check():
    if (root/'PAUSE').exists():raise InterruptedError()
def csvrows(file):return list(csv.reader((source/file).open(encoding='utf-8-sig')))[1:]
def get(f):return json.loads(f.read_text('utf-8-sig'))
def save(p,raw):
    check()
    if p.exists():assert p.read_bytes()==raw,p
    else:
        with p.open('xb')as f:f.write(raw)
u=json.loads((work/'舆图.js').read_text('utf8').strip().removeprefix('window.GARDEN=')[:-1])
works=u['works']
assert len(works)==1441
supp={e['no']:e for e in get(root/'data/supplements60.json')}
pages={(int(i),int(p)):h for i,kind,p,mean,var,h,old,error in csvrows('逐页检查.csv') if h}
fileindex=csvrows('卷册校验.csv')
issues=get(root/'tmp/audit30/source152.json')
matches=get(root/'tmp/research30/origin.json')
assert int(issues['文件字节'])==works[152]['size'] and issues['原件SHA256']==works[152]['sha']
assert all(matches[str(k)]['correlation']>.998 and matches[str(k)]['mean_absolute_error']<2 for k in (204,205))
src=Path(r'references').resolve()
with zipfile.ZipFile(src/works[57]['file'])as z:
    paragraphs=ElementTree.fromstring(z.read('word/document.xml')).findall('.//{*}p')
    assert len(paragraphs)==24 and any('四十景' in ''.join(p.itertext())for p in paragraphs)
refs=defaultdict(list)
for mode,qset in [('main',u['pts']),('geo',u['objects']),('plate',u['copper'])]:
    for q in qset:
        check()
        label=q['title'] if mode=='plate' else q['name']
        for i,p,s in q['refs']+q.get('variant',{}).get('refs',[]):
            assert p==0 or (i,p)in pages,(i,p,s)
            link=mode+'-'+str(q.get('id',q['no']if 'no'in q else 0))
            if mode=='plate':link='main-'+str(q['no'])
            refs[i].append([p,link,label,s])
links=defaultdict(list);peers=defaultdict(list);slices={}
# 逐页记录。分本和合订本页码分别为一基。
def pair(i,j,k,p):
    assert pages[i,j]==pages[k,p] and len(pages[i,j])==64
    links[i].append([j,k,p]);peers[k].append([p,i,j])
for i,file,k,p,reason in csvrows('合订与拆页核对.csv'):
    i,k,p=map(int,(i,k,p))
    assert works[i]['file']==file and reason=='同图' and works[i]['pages']==1
    pair(i,1,k,p)
assert len(links)==446
offset=0
for i in (564,565,566,567):
    for j in range(1,works[i]['pages']+1):pair(i,j,568,offset+j)
    offset+=works[i]['pages']
assert offset==works[568]['pages']==228
for i,q in enumerate(works):
    assert i==q['no'] and fileindex[i][2]==q['file'] and fileindex[i][4]==q['sha']
    assert (src/q['file']).stat().st_size==q['size']
# 目录跳转并标明所用页序。原始四十景图以题名为索引。
for a in csvrows('四十景异本对照.csv'):
    num,name,place,visit,original,orig,gouache,ordinal,lith,poem,poemwork,poempage,note=a
    pairs=[(int(original),0),(58,int(orig)),(59,int(gouache)),(207,int(lith)),(568,int(poem)),(int(poemwork),int(poempage))]
    assert [int(poempage),568,int(poem)]in links[int(poemwork)]
    for i,p in pairs:
        assert p==0 or (i,p)in pages
        slices.setdefault(i,[]).append([p,'main-'+place,name,'四十景第'+num+'景。'+(note or '同景分册起页。')])
notes={
 7:'全幅正拍。可核三园名称、方位与相邻关系，印章遮盖处未据此补房。',
 8:'斜拍全图，核对题签朝向和画面边缘。透视压缩明显，不从照片量距。',
 9:'展平全图，核对折线、印章与园墙的关系。印刷折缝不作为水岸。',
 10:'画面中下部放大，可见南部宫门与东南园之间的相对位置。',
 11:'俯拍全图，核对福海周边和图面分区。斜向拍摄，不用于定柱距。',
 12:'全幅斜拍，核对图框及两园分界。非独立测绘版本。',
 13:'绮春园局部，作东西转角房和绣漪轩的方位提示。另以建筑图核对尺寸。',
 14:'东北角局部，可辨福海、长春园与北边西洋楼的相对位置。',
 15:'前夹板。题签识别画题和上册，木色与题字不作为宫殿用色或匾额原样。',
 56:'后夹板。装帧资料，确定与前夹板所夹图幅的范围。',
 57:'图咏说明，24 个段落。用以识别画本、题咏与书画分工。年代和收藏史有待专档互校。',
 152:'第 227 页为残图。页树列至 296，末尾连续 25,684,388 字节为零，后 69 页无法从该本读取。',
 153:'后出示意图，以四十景标号和三园轮廓交叉查名。斜投影、夸大殿宇，不作测绘底图。',
 203:'中路地盘画样的 TIFF 母图，7504 × 7904 像素。',
 204:'中路地盘画样的 JPEG 2000 服务图，7504 × 7904 像素。',
 205:'中路地盘画样的 JPEG 服务图，7504 × 7904 像素。',
 587:'勒鲁日图集，域外转绘。'
}
assoc=defaultdict(list)
for j in range(898,1441):assoc[supp[j]['id']].append(j)
assert len(assoc)==80
rows=[]
for q in works:
    check()
    i=q['no']
    note=notes.get(i,'');grp=[];alt=[]
    if i in links:
        k=links[i][0][1]
        note=('拆页图像与' if q['pages']==1 else '分册各页与')+'资料 '+str(k)+'《'+works[k]['title']+'》同分辨率灰度小图一致。'
        if q['pages']==1:note+='对应合订本文件第 '+str(links[i][0][2])+' 页。'
        for j,k,p in links[i]:
            alt.extend([[j,key,name,'合本第 '+str(p)+' 页。'+why] for pp,key,name,why in refs[k] if p==pp])
    elif i in peers:
        note='本册有 '+str(len(peers[i]))+' 页与单页或分卷本逐一对应，同一底本的重印按一份图证理解。'
    if i in supp:
        t=supp[i]
        if 898<=i<1441:
            assert q['sha']==t['sha'] and t['id'].startswith('园')
            grp=[j for j in assoc[t['id']] if j!=i]
            assert all(i!=j and 898<=j<1441 and t['sha']==supp[j]['sha'] and i in supp[j]['peer']for j in t['peer'])
            note=t['about'].strip()
            if i>=992:note+=' 按同一篇文章的标题、题注和图号对看。'
            if t['peer']:note+=' 本图与资料 '+ '、'.join(str(j)for j in t['peer'])+' 是同一文件，合计一份图证。'
            if i==910:note+=' 第 96、99 文件页各有一块局部图层损坏。可读底图供核位置，缺损处排除在量距、定构和计数之外。'
            if i==898:note+=' 现代栽培与养护数据只辅助辨认植被，不用于推定清代品种和密度。'
        elif 589<=i<898:
            assert q['sha']==t['sha']and t['id'].startswith('Y')
            note=t['about'].strip()
            grp=t['peer']
            assert all(i in supp[j]['peer']for j in grp)
            if i==589:note+=' 与 588 第 52 页图 8 同源，所附断代约在同治十二至十三年，不能作为第二件独立的火前图样。'
            if i in (610,623):note+=' 与另一份海晏堂西面合看，图像文件并非相同，构图相近。'
        elif i==574:note='以片头首帧为零点，时间标为时分秒。片中数字复原、旧图展示、实拍与表演分开核读。数字模型可供形制参照，不单独用来确定年代或高度。'
        elif i==585:note='图档购藏、编目与研究史。辨别底图来历、年代和后人重绘，仅凭档案名称不定建筑位置。'
        elif i==586:note='页码按文件顺序，书页 1 对应文件第 13 页。区分园图所见与作者的格局解释，复原时优先用实物、工程档或可靠的晚期图样。'
        elif i==588:note='PDF 文件第 10 至 13 页对应书页 12 至 15。卷首三园图可查地物有无和相对位置。墙线、开间及改建年代分别参照后文、样式雷图与遗址勘察。第 100 至 102 页有绮春园分路、增墙年代及分幅图。'
        elif i==587:note='勒鲁日图集。文件第16、44页核对题名与图序，第70、74页另辨湖景和宫殿题名。与四十景图咏同源的图像不重复计证。域外转绘不直接用来确定末期实物。'
        elif i==573:note='增补图录 505 页。页码按 PDF 文件顺序。藏品实照、清代图像及后绘图各依出处注明。'
        else:
            note='选自《'+Path(t['origin']).stem+'》。选页依次对应原文件第 '+ '、'.join(map(str,t['pages']))+' 页。混排页仅保留相应图文。原书 SHA-256 '+t['sha']+'。'
    if 7<=i<=14:
        note+=' 八张照片为同一张《圆明园原貌图》的全貌、局部或斜拍。'
        grp=[j for j in range(7,15)if j!=i]
    if i in (15,56,57):grp=[j for j in (15,56,57,58)if j!=i]
    if i in (203,204,205):
        grp=[j for j in (203,204,205)if j!=i]
        note+=' 三图同版。三色小样与母图相关系数均大于 0.998。仅列思顺堂重修方案，不据此改建九洲清晏。'
        if i!=205:alt=refs[205].copy()
    if i in slices and i not in (58,59,207,568):alt+=slices[i]
    how='直接引证' if i in refs else '同版拆页' if i in links and q['pages']==1 else '分册互校' if i in links else '图像互校' if i in (203,204) else '装帧说明' if i in (15,56,57) else '后出图示'
    if 589<=i<898 and not refs.get(i):
        how='馆藏图像待考' if i<794 else '文字备查'
    if i>=898 and not refs.get(i):
        how='同篇配图' if i>=992 else '正文与附件互校' if grp else '专题背景'
    assert refs.get(i) or (i in links or i in notes or (589<=i<1441 and i in supp)),i
    if not note:note='相关景物与文件页序见下列定位。'
    rows.append(dict(i=i,how=how,title=q['title'],file=q['file'],href=q['href'],kind=q['kind'],sha=q['sha'],
            pages=q['pages'],vis=sorted(refs.get(i,[])),alt=sorted(alt),pairs=links.get(i,peers.get(i,[])),group=grp,note=note))
tot=sum(len(r['vis'])for r in rows)
summary=dict(files=len(rows),citations=tot,by=dict(Counter(t['how']for t in rows)),tested=sum(len(v)for v in links.values()),grid=matches)
stats=get(root/'tmp'/('edition'+n)/'guidecheck.json')
assert summary['by']['直接引证']==stats['cited'] and tot==stats['refs'] and summary['tested']==674
print('PASS SHELF',summary)
buf=io.StringIO()
wr=csv.writer(buf,lineterminator='\n')
wr.writerow(['资料号','组别','档名','文件页数（非PDF为0）','核读方式','直接引证条数','直接引证页（图像与影像标0）','同图关系（本页/他卷/他页）','取用说明','SHA-256'])
for r in rows:
    wr.writerow([r['i'],r['kind'],r['file'],r['pages'],r['how'],len(r['vis']),' '.join(map(str,sorted({q[0]for q in r['vis']}))),
                 ' '.join('/'.join(map(str,p))for p in r['pairs']),r['note'],r['sha']])
save(audit/'资料取用与卷页.csv',buf.getvalue().encode('utf-8-sig'))
save(audit/'shelf.json',json.dumps(summary,ensure_ascii=False,indent=2).encode())
if 'index' not in sys.argv:
    raw=json.dumps(rows,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
    html=(root/'web/资料回查.html').read_text('utf8').replace('__CATALOG__',raw)
    save(work/'资料回查.html',html.encode())
