"""海晏堂西水车房。核实回读数，按真实方块位置形成两组平行投影。"""
from volume import *
import shutil,base64,json
from PIL import Image
loc=audit/'wheel'
loc.mkdir(exist_ok=True)
images=loc/'剖面'
images.mkdir(exist_ok=True)
mode=sys.argv[1]
world=Volume(3936,60,608,4064,115,688,*sys.argv[2:4] if mode=='zip'else [])
water=world.cells((3985,82,642,4040,85,654),'water')
assert water==55*12*3 and world.cells((3985,81,642,4040,82,654),'iron_block')==55*12
axis=[3976,81,641]
for dx,dy in [(0,6),(4,4),(6,0),(4,-4),(0,-6),(-4,-4),(-6,0),(-4,4)]:
    for dz in (-1,0,1):
        assert world.block(axis[0]+dx,axis[1]+dy,axis[2]+dz)=='barrel'
assert world.cells((3968,74,639,3985,89,644),'barrel')==24
for z in range(637,646):
    assert world.block(3976,81,z)=='stripped_spruce_log' if 638<=z<=644 else world.block(3976,81,z)=='stripped_dark_oak_log'
    assert PROP[world.val(3976,81,z)]['axis']=='z'
for z in (638,644):
    for x in (3974,3978):
        for y in range(70,81):assert 'log'in world.block(x,y,z)
for z in (640,641,642):
    for x in range(3972,3981):
        assert world.block(x,66,z)=='polished_andesite'
    for x,y in [(3979,67),(3980,68)]:
        assert world.block(x,y,z)=='polished_diorite_stairs' and PROP[world.val(x,y,z)]['facing']=='east'
for x in (3972,3973):
    assert world.block(x,66,643)=='polished_andesite'
    assert world.block(x,67,643) in ('cave_air','air') and world.block(x,68,643) in ('cave_air','air')
if int(n)>=49:
    # 资料152页223图2只示槽壁、侧缺与端阶。西槽借其形，石英代白色长条石。
    for x,side in ((3971,'west'),(3974,'east')):
        at=world.val(x,68,643)
        assert NAME[at]=='smooth_quartz_stairs' and PROP[at]['facing']==side and PROP[at]['half']=='bottom'
    for x in (3972,3973):
        at=world.val(x,68,644)
        if int(n)>=75:
            # 发掘照只显示凹肩外阴面，外沿收低。两级在长槽东端，肩间不另添第三级。
            assert NAME[at]=='polished_deepslate_slab'and PROP[at]['type']=='bottom'
            assert world.block(x,67,644)=='polished_deepslate'
            assert world.block(x,69,644) in ('air','cave_air')
        else:assert NAME[at]=='polished_deepslate_stairs' and PROP[at]['facing']=='south'
    if int(n)>=60:
        # 资料152图2，远壁压顶止于端角之前。近壁长石连续至端石。
        for x in range(3972,3980):
            cap='smooth_stone_slab' if x in (3972,3974,3977,3979)else 'polished_andesite_slab'
            wall=['polished_andesite','white_terracotta'] if int(n)>=75 and x<=3975 else ['andesite','smooth_sandstone']
            assert [world.block(x,y,639)for y in (67,68,69)]==wall+[cap]
            assert PROP[world.val(x,69,639)]['type']=='bottom'
        assert [world.block(3980,y,639)for y in (67,68,69)]==['andesite','polished_diorite','air']
        for x in range(3975,3981):assert world.block(x,68,643)=='white_concrete'
        for z in (639,643):assert [world.block(3981,y,z)for y in (68,69)]==['polished_diorite','air']
    else:
        for x in range(3972,3981):
            assert [world.block(x,y,639)for y in (67,68,69)]==['andesite','smooth_sandstone','stone_brick_slab']
        for x in range(3975,3982):assert world.block(x,68,643)=='smooth_quartz'
else:
    for x in (3971,3974):assert world.block(x,68,643)=='polished_diorite_stairs'
dry=world.cells((3971,66,639,3982,75,645),'water')
assert dry==0
gap=[world.block(3976,y,641)for y in range(67,75)]
assert set(gap)<={'cave_air','air'},gap
report=dict(**world.report(),axis=axis,barrels=24,supports=4,stairWidth=3,water=water,troughWater=dry,clearance=len(gap),basin=[3985,82,642,4040,85,654],base=[3971,66,639,3982,69,644])
packed=audit/'wheel-packed.json'
if mode=='zip':
    assert json.loads((loc/'verify.json').read_text('utf8'))==json.loads(json.dumps(report))
    packed.write_text(json.dumps(report,indent=1),'utf8')
    print('PASS wheel ZIP',report)
    sys.exit()
(loc/'verify.json').write_text(json.dumps(report,indent=1),'utf8')
print('PASS wheel Anvil',report)
# 横剖 Z 从南墙入室，横向 X 正向，画幅 [3954,3999)，高度 [62,107)。
# 平剖 Y 从屋脊往下，左西右东，上北下南。平面 Z 范围 [626,671)。
group=world.cut(3954,62,626,3999,107,671)
codes,values=np.unique(group,return_inverse=True)
assert len(codes)<256,len(codes)
keys=[string(int(c)) for c in codes]
body={'bounds':[3954,62,626],'dim':45,'keys':keys,'grid':base64.b64encode(values.astype('u1').tobytes()).decode(),'digest':world.sha}
(loc/'data.json').write_text(json.dumps(body,ensure_ascii=False,separators=(',',':')),'utf8')
if mode=='check':sys.exit()
def shoot(axis,d):
    name=images/(axis+str(d)+'.webp')
    if name.exists():
        with Image.open(name)as pic:
            assert pic.size==(990,990);pic.verify()
        return
    if axis=='z':
        args=(3976.5,84.5,727),(3976.5,84.5,648.5),(3954,62,626,3999,107,d+1)
    else:
        args=(3976.5,158,648.500001),(3976.5,84.5,648.5),(3954,62,626,3999,d+1,671)
    eye,aim,bounds=args
    world.image(name,eye,aim,990,990,limits=bounds,ortho=45,ss=2,sun=(-.41,.85,.58))
def scenes():
    for axis,nums in [('z',[642,641,644,648,667,651,636,630]),('y',[68,69,75,81,84,85,91,101])]:
        for d in nums:shoot(axis,d)
    for axis,nums in [('z',range(668,627,-1)),('y',range(104,65,-1))]:
        for d in nums:
            check()
            shoot(axis,d)
            if not d%5:print(axis,d,flush=True)
if mode=='paint':
    scenes()
    print('MEASURED',len(list(images.glob('*.webp'))))
elif mode=='guide':
    guide=tmp/('guide'+n)
    assert guide.is_dir() and json.loads(packed.read_text())['sha256']==world.sha
    page=(ROOT/'web/西水车房.html').read_text('utf8')
    assert page.count('@@DATA@@')==1
    page=page.replace('@@DATA@@',(loc/'data.json').read_text('utf8'))
    (guide/'西水车房.html').write_text(page,'utf8')
    js=page.split('<script>')[1].split('</script>')[0]
    (loc/'check.js').write_text(js,'utf8')
    for k,a,b in [('y',66,104),('z',628,668)]:
        for d in range(a,b+1):
            check()
            p=images/(k+str(d)+'.webp')
            with Image.open(p)as pic:
                assert pic.size==(990,990);pic.verify()
            (guide/'剖面').mkdir(exist_ok=True)
            shutil.copyfile(p,guide/'剖面'/p.name)
    fn=guide/'atlas.js'
    s=fn.read_text('utf8')
    anchor='function teaLink(n){'
    if 'function wheelLink('not in s:
        assert s.count(anchor)==1
        k="""function wheelLink(n){
 if(+n!==78)return '';
 return '<a class="wall-open" style="text-decoration:none;color:inherit" href="西水车房.html"><span>西水车房</span><b>剖看木轮、石槽和锡海</b><span>打开 ↗</span></a>'
}
"""
        s=s.replace(anchor,k+anchor)
    if s.count('$'+'{wheelLink(')==0:
        for obj in ['q.parent','p.no']:
            anchor='$'+'{teaLink('+obj+')}'
            assert s.count(anchor)==1
            s=s.replace(anchor,'$'+'{wheelLink('+obj+')}\n '+anchor)
        fn.write_text(s,'utf8')
    assert s.count('$'+'{wheelLink(')==2
    print('PASS wheel guide',len(page),'80 frames','sha',world.sha)
