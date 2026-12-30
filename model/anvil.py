"""直接写入 Minecraft Java 1.20.1 Anvil 存档，无需模组。坐标数组顺序为 Z,Y,X。"""
from pathlib import Path
import math, json, os, io, struct, time, zlib, gzip, functools
import numpy as np
from numba import njit
import nbtlib as nbt
from nbtlib import Compound as C, List as L, String as S, Int as I, Long, Float, Byte
from blockstates import *
LOW,HIGH=48,191
NY=HIGH-LOW+1
WORLD='圆明三园·复原游览'
TITLE='圆明三园  ·  长春与绮春'
SEED=170717441860
VERSION=3465
def compound(**kw):return C(kw)
def level_dat(dest,spawn,yaw=180,datapack=False):
    flat=[('bedrock',1),('stone',124),('dirt',2),('grass_block',1)]
    gen=compound(type=S('minecraft:flat'),settings=compound(biome=S('minecraft:plains'),features=Byte(0),lakes=Byte(0),structure_overrides=L[S](),layers=L[C]([compound(block=S('minecraft:'+b),height=I(h))for b,h in flat])))
    dim={'minecraft:overworld':compound(type=S('minecraft:overworld'),generator=gen)}
    for d in ['the_nether','the_end']:
        m='minecraft:'+d
        key='minecraft:'+d[4:]
        params=compound(type=S('minecraft:multi_noise'),preset=S('minecraft:nether')) if d=='the_nether' else compound(type=S('minecraft:the_end'))
        dim[m]=compound(type=S(m),generator=compound(type=S('minecraft:noise'),settings=S(key),biome_source=params))
    rules={k:S('false')for k in ('doDaylightCycle','doWeatherCycle','doMobSpawning','doTraderSpawning','doPatrolSpawning','doInsomnia','doFireTick','mobGriefing','announceAdvancements')}
    rules.update(spawnRadius=S('0'),randomTickSpeed=S('0'),keepInventory=S('true'))
    x,y,z=map(int,spawn)
    packs=['vanilla']+(['file/three_gardens'] if datapack else [])
    root=compound(DataVersion=I(VERSION), version=I(19133), Version=compound(Id=I(VERSION),Name=S('1.20.1'),Series=S('main'),Snapshot=Byte(0)),
        LevelName=S(TITLE), GameType=I(1), Difficulty=Byte(0), DifficultyLocked=Byte(0),hardcore=Byte(0),
        allowCommands=Byte(1),initialized=Byte(1),Time=Long(0),DayTime=Long(3800),LastPlayed=Long(int(time.time()*1000)),
        raining=Byte(0),thundering=Byte(0),rainTime=I(0),thunderTime=I(0),clearWeatherTime=I(0),
        SpawnX=I(x),SpawnY=I(y),SpawnZ=I(z),SpawnAngle=Float(yaw),GameRules=C(rules),
        enabled_features=L[S]([S('minecraft:vanilla')]),DataPacks=compound(Enabled=L[S](map(S,packs)),Disabled=L[S]()),
        WorldGenSettings=compound(seed=Long(SEED),generate_features=Byte(0),bonus_chest=Byte(0),dimensions=C(dim)))
    dest=Path(dest)
    dest.mkdir(parents=True,exist_ok=True)
    nbt.File({'Data':root},gzipped=True).save(dest/'level.dat')
    data=nbt.load(dest/'level.dat')['Data']
    assert int(data['DataVersion'])==VERSION and int(data['SpawnZ'])==z
def utf(s):
    a=s.encode('utf8')
    return len(a).to_bytes(2,'big')+a
def field(k,t):return bytes([t])+utf(k)
def byte(k,v):return field(k,1)+struct.pack('b',v)
def num(k,v):return field(k,3)+struct.pack('>i',v)
def lo(k,v):return field(k,4)+struct.pack('>q',v)
def word(k,v):return field(k,8)+utf(v)
def seq(k,t,n):return field(k,9)+struct.pack('>bi',t,n)
def la(k,arr):return field(k,12)+len(arr).to_bytes(4,'big')+arr.astype('>u8',copy=False).tobytes()
def obj(k,content):return field(k,10)+content+b'\x00'
@functools.lru_cache(65536)
def palette_item(i):
    d=PROP[i]
    return word('Name','minecraft:'+NAME[i])+(obj('Properties',b''.join(word(k,v) for k,v in d.items())) if d else b'')+b'\0'
@functools.lru_cache(30)
def biome(name):
    return obj('biomes',seq('palette',8,1)+utf('minecraft:'+name))
@functools.lru_cache(8192)
def uniform(i):
    return obj('block_states',seq('palette',10,1)+palette_item(i))
@njit(cache=True,nogil=True)
def pack(vals,bits):
    per=64//bits
    total=len(vals)
    dst=np.zeros((total+per-1)//per,np.uint64)
    for k in range(len(dst)):
        v=np.uint64(0)
        for j in range(min(per,total-k*per)):
            v|=np.uint64(vals[k*per+j])<<np.uint64(j*bits)
        dst[k]=v
    return dst
@njit(cache=True,nogil=True)
def make_section(blocks,lut,ids,pal):
    count=0
    for y in range(16):
        for z in range(16):
            for x in range(16):
                i=blocks[z,y,x]
                pos=lut[i]
                if pos==-1:
                    pos=count
                    lut[i]=count
                    pal[count]=i
                    count+=1
                ids[y*256+z*16+x]=pos
    for j in range(count):
        lut[pal[j]]=-1
    return count
@njit(cache=True,nogil=True)
def heights(chunk):
    h=np.zeros((4,256),np.uint16)
    entities=[]
    for z in range(16):
        for x in range(16):
            k=x+16*z
            h0=0;h1=0;h2=0;h3=0
            for y in range(chunk.shape[1]-1,-1,-1):
                i=chunk[z,y,x]
                if i==AIR or i==CAVE_AIR or i==VOID_AIR:continue
                if BE_MASK[i]:entities.append((x,y+LOW,z,int(i)))
                v=y+LOW+65
                if h0==0:h0=v
                if FLOOR[i] and h1==0:h1=v
                if MOTION[i] and h2==0:h2=v
                if MOTION[i] and not LEAVES[i] and h3==0:h3=v
            h[0,k]=h0;h[1,k]=h1;h[2,k]=h2;h[3,k]=h3
    return h,entities
@functools.lru_cache(128)
def base_section(y):
    if y==-4:
        a=np.ones(4096,np.uint16)
        a[:256]=0
        return obj('block_states',seq('palette',10,2)+palette_item(BEDROCK)+palette_item(STONE)+la('data',pack(a,4)))
    return uniform(STONE if y<LOW//16 else AIR)
@functools.lru_cache(16)
def base_sections(bio):
    common=biome(bio)
    return [b''.join(byte('Y',j)+common+base_section(j)+b'\0'for j in rows) for rows in (range(-4,LOW//16),range((HIGH+1)//16,20))]
def entity(x,y,z,i,labels):
    n=NAME[i]
    kind=BE[i]
    a=word('id','minecraft:'+kind)+num('x',x)+num('y',y)+num('z',z)+byte('keepPacked',0)
    if kind in ('sign','hanging_sign'):
        def side(content):
            lines=list(content[:4])+['']*4
            return seq('messages',8,4)+b''.join(utf(json.dumps({'text':s},ensure_ascii=False,separators=(',',':'))) for s in lines[:4])+word('color','yellow' if content else 'black')+byte('has_glowing_text',int(bool(content)))
        front=labels.get((x,y,z),())
        a+=obj('front_text',side(front))+obj('back_text',side(()))+byte('is_waxed',1)
    elif kind in ('barrel','chest','trapped_chest','furnace','smoker','blast_furnace','brewing_stand','campfire','hopper','dispenser','dropper','shulker_box','chiseled_bookshelf'):
        a+=seq('Items',10,0)
    return a+b'\0'
PREFIX=field('',10)+num('DataVersion',VERSION)+num('yPos',-4)+word('Status','minecraft:full')+lo('LastUpdate',0)+lo('InhabitedTime',0)+byte('isLightOn',0)
TAIL=seq('block_ticks',10,0)+seq('fluid_ticks',10,0)+seq('PostProcessing',9,0)+obj('structures',obj('References',b'')+obj('starts',b''))+b'\0'
HEIGHT_NAMES=['WORLD_SURFACE','OCEAN_FLOOR','MOTION_BLOCKING','MOTION_BLOCKING_NO_LEAVES']
def encode_chunk(cx,cz,chunk,buf,labels,bio='plains',compression=5):
    lut,ids,pal=buf
    lower,upper=base_sections(bio)
    hm,entities=heights(chunk)
    high=int(hm[0].max())-65
    common=biome(bio)
    parts=[PREFIX,num('xPos',cx),num('zPos',cz),seq('sections',10,24),lower]
    for y in range(LOW,HIGH+1,16):
        states=uniform(0)
        if y<=high:
            count=make_section(chunk[:,y-LOW:y-LOW+16,:],lut,ids,pal)
            if count==1:
                states=uniform(int(pal[0]))
            else:
                bits=max(4,(count-1).bit_length())
                entries=b''.join(palette_item(int(i))for i in pal[:count])
                states=obj('block_states',seq('palette',10,count)+entries+la('data',pack(ids,bits)))
        parts.extend((byte('Y',y//16),common,states,b'\0'))
    parts.extend((upper,obj('Heightmaps',b''.join(la(k,pack(vals,9))for k,vals in zip(HEIGHT_NAMES,hm))),seq('block_entities',10,len(entities))))
    for x,y,z,i in entities:
        parts.append(entity(cx*16+x,y,cz*16+z,i,labels))
    parts.append(TAIL)
    return zlib.compress(b''.join(parts),compression),len(entities)
def buffers():return np.full(N,-1,dtype='i4'),np.empty(4096,'u2'),np.empty(4096,'u2')
def write_region(dest,rx,rz,array,labels=None,bio='plains',chunks=None):
    """512 × 512 区域；array[z, y-48, x] 是方块编号。"""
    folder=Path(dest)/'region'
    folder.mkdir(parents=True,exist_ok=True)
    target=folder/f'r.{rx}.{rz}.mca'
    temp=target.with_suffix('.part')
    header=bytearray(8192)
    stamp=int(time.time())
    buf=buffers()
    label=labels or {}
    cnt=entities=0
    with temp.open('wb')as f:
        f.write(header)
        for z in range(32):
            for x in range(32):
                if chunks is not None and not chunks[z,x]:continue
                cell=array[z*16:z*16+16,:,x*16:x*16+16]
                assert cell.shape==(16,NY,16)
                data,ec=encode_chunk(rx*32+x,rz*32+z,cell,buf,label,bio if isinstance(bio,str) else bio[z,x])
                cnt+=1
                entities+=ec
                start=f.tell()//4096
                size=(len(data)+5+4095)//4096
                if size>=256:raise ValueError('chunk too large')
                k=4*(x+32*z)
                struct.pack_into('>I',header,k,(start<<8)|size)
                struct.pack_into('>I',header,4096+k,stamp)
                f.write((len(data)+1).to_bytes(4,'big')+b'\x02'+data)
                f.write(bytes(size*4096-5-len(data)))
        f.seek(0)
        f.write(header)
    temp.replace(target)
    return cnt,entities,target.stat().st_size
def read_chunk(dest,cx,cz):
    with (Path(dest)/'region'/f'r.{cx//32}.{cz//32}.mca').open('rb')as f:
        f.seek((cx%32+(cz%32)*32)*4)
        pos=int.from_bytes(f.read(3),'big')
        if not pos:raise KeyError((cx,cz))
        f.seek(4096*pos)
        n=int.from_bytes(f.read(4),'big')
        assert f.read(1)==b'\x02'
        raw=zlib.decompress(f.read(n-1))
        stream=io.BytesIO(raw)
        doc=nbt.File.parse(stream)
        assert stream.tell()==len(raw)
        assert (int(doc['xPos']),int(doc['zPos']))==(cx,cz)
        return doc
def decode_chunk(doc):
    result=np.zeros((16,384,16),'u2')
    for sec in doc['sections']:
        y=int(sec['Y'])*16+64
        state=sec['block_states']
        pal=np.asarray([sid(combine(str(d['Name']),d.get('Properties',{})))for d in state['palette']],dtype='u2')
        if len(pal)==1:
            result[:,y:y+16,:]=pal[0]
            continue
        bits=max(4,(len(pal)-1).bit_length())
        per=64//bits
        data=np.asarray(state['data'],dtype=np.int64).view(np.uint64)
        bins=np.arange(per,dtype=np.uint64)*bits
        ii=((data[:,None]>>bins)&((1<<bits)-1)).ravel()[:4096]
        result[:,y:y+16,:]=pal[ii].reshape((16,16,16)).transpose(1,0,2)
    return result
def test():
    dest=Path('tmp/anvil-test')
    level_dat(dest,(-20,69,16))
    rng=np.random.default_rng(411)
    arr=np.zeros((512,NY,512),'u2')
    arr[:,:16,:]=STONE
    arr[:,16:21,:]=GRASS
    arr[:32,21:46,:32]=rng.choice([sid('lantern'),sid('spruce_sign[rotation=1]'),sid('water'),sid('bamboo[age=1]'),sid('dark_oak_stairs[facing=east]')],size=(32,25,32))
    arr[:16,48:64,:16]=np.arange(4096,dtype='u2').reshape(16,16,16)
    c=np.zeros((32,32),bool)
    c[:3,:3]=True
    print(write_region(dest,-1,0,arr,chunks=c))
    for x in range(3):
        for z in range(3):
            doc=read_chunk(dest,-32+x,z)
            sec=decode_chunk(doc)
            assert np.all(sec[:,0,:]==BEDROCK)
            assert np.array_equal(sec[:,LOW+64:HIGH+65,:],arr[z*16:(z+1)*16,:,x*16:(x+1)*16])
    print('9 chunks verified, 884736 cells and 4096-state section')
if __name__=='__main__':test()
