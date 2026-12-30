"""Offline documentation made from the user's two Qing albums and the actual locked map indices."""
from albums import src,read,check,painting,readleaf,sha,np,cv2,dump,Image,ROOT,CACHE,palette,sys,json,Path
import shutil,os
n=CACHE.name.removeprefix('stage')
guide=ROOT/'tmp'/('guide'+n)
shelf=CACHE/'tablets'
proc=src/'detail'
def originals():
    proc.mkdir(exist_ok=True)
    sizes=[]
    for d in read(src/'leaf.json'):
        check()
        name=d['name']
        rgb=readleaf(d['book'],d['leaf'])
        assert sha(painting(rgb,name).tobytes())==d['original']
        h,w,_=rgb.shape
        left,top,right,bottom=(.502,.127,.956,.936) if name=='绢本' else (.076,.053,.924,.936)
        image=Image.fromarray(rgb[round(top*h):round(bottom*h),round(left*w):round(right*w)])
        sizes.append(image.size)
        image.thumbnail((800,800),Image.Resampling.LANCZOS)
        title=('s' if d['book']==58 else 'w')+f"{d['view']:02}"
        image.save(proc/(title+'.webp'),quality=91,method=3)
        if len(sizes)%10==0:print(len(sizes),title,image.size,flush=True)
    print('画本取景',len(sizes),min(sizes),max(sizes))
if __name__=='__main__' and sys.argv[1]=='originals':originals()


def makebook():
    check()
    album=read(shelf/'albums.json')
    maps=np.load(src/'maps.npy',allow_pickle=False)
    p=palette()
    assert sha(maps.tobytes())==album['sha']
    data=json.loads((guide/'舆图.js').read_text('utf8').split('window.GARDEN=')[1].rstrip()[:-1])
    folder=guide/'画本'
    folder.mkdir(exist_ok=True)
    sheets=[]
    for k,st in enumerate(data['forty'],1):
        item=next(d for d in data['pts']if d['no']==st)
        q=item['variant']
        assert q['view']==k,(st,k,q)
        pair=album['items'][2*k-2:2*k]
        assert len(pair)==2
        for d in pair:
            check()
            i=d['map']-album['start']
            assert d['view']==k and d['station']==st and d['title']==q['title']
            assert [d['book'],d['leaf']]in[t[:2]for t in q['refs']]
            assert sha(maps[i].tobytes())==d['sha']
            basename=d['item'].split('/')[1]
            Image.fromarray(p[maps[i]]).save(folder/(basename+'.png'))
            with Image.open(folder/(basename+'.png'))as pic:
                assert np.array_equal(np.asarray(pic),p[maps[i]])
            image=proc/(basename+'.webp')
            with Image.open(image)as im:
                im.load()
                assert max(im.size)==800 and min(im.size)>600
            shutil.copyfile(image,folder/image.name)
        shots=[dict(f='图册/'+s['file'],cap=s['caption'])for s in item['photos']]
        if k==7:shots.append(dict(f='地物/0185.webp',cap='从钟楼的东南面看白盘与指针。'))
        for d in shots:assert (guide/d['f']).is_file()
        sheets.append(dict(view=k,st=st,heads=pair,name=item['name'],caption=q['title'],remark=q['remark'],shots=shots,look=item['look'],choice=item['choice'],cmd=item['cmd'],refs=item['refs'],strength=item['strength']))
    assert [d['view']for d in sheets]==list(range(1,41))
    assert sheets[27]['st']==128
    scene=json.dumps(sheets,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
    template=(ROOT/'web'/'album.html').read_text('utf8')
    assert template.count('__ALBUM__')==1
    (guide/'双本对读.html').write_text(template.replace('__ALBUM__',scene),'utf8')
    (shelf/'check-album.js').write_text(template.replace('__ALBUM__',scene).split('<script>')[1].split('</script>')[0],'utf8')
    script=guide/'atlas.js'
    key='<p class="minor">绢本、画谱和后印图咏可互相比读。'
    more='''<div class="two-albums">
 <a class="two-images" href="双本对读.html#${v.view}" title="并看画本和三园实景">
 <img loading="lazy" width="128" height="128" src="画本/s${pad(v.view,2)}.png" alt="绢本地图"><img loading="lazy" width="128" height="128" src="画本/w${pad(v.view,2)}.png" alt="水粉本地图"></a>
 <div class="actionline"><a class="open-book" href="双本对读.html#${v.view}">并看画本与实景 ↗</a>${cmd('/function ymy:album/n'+pad(v.view,2),'复制选画指令')}</div></div>
 '''
    text=script.read_text('utf8')
    assert text.count(key)==1
    if 'two-albums'not in text:script.write_text(text.replace(key,more+key),'utf8')
    css=guide/'atlas.css'
    if '.two-albums'not in css.read_text('utf8'):
        with css.open('a',encoding='utf8')as f:
            f.write('''
.two-albums{padding-top:10px}.two-images{display:flex;justify-content:center;gap:6px}.two-images img{width:46%;height:auto;max-width:156px;image-rendering:pixelated;border:1px solid var(--line)}.two-albums .open-book{color:var(--pine);font-size:13px;font-weight:600;line-height:32px;text-decoration:underline;text-underline-offset:4px}.two-albums .actionline{align-items:center;justify-content:space-around;flex-wrap:wrap}
''')
    print('双本对读',len(sheets),'组',sum(len(t['shots'])for t in sheets),'个模型视图',len(list(folder.glob('*.png'))),'张原版地图',len(list(folder.glob('*.webp'))),'张原本局部',flush=True)
if __name__=='__main__'and sys.argv[1]=='guide':makebook()
