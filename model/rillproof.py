"""Recheck the final frozen grid, without any patch overlays."""
from pathlib import Path
import sys,numpy as np,json
from collections import deque
from compose import region_box,check
from stage import CACHE,ROOT
from blockstates import WATER,NAME,SOLID
from anvil import LOW
import walk
def test(folder):
 check()
 l,t,r,d=1650,1240,1820,1450
 a=region_box(l,t,r,d,folder)
 fl=walk.rules()[a]
 can=((fl[:,:-2,:]&2)!=0)&((fl[:,1:-1,:]&4)!=0)&((fl[:,2:,:]&4)!=0)
 start=(1704,69,1304);todo=deque([start]);vst={start}
 assert can[start[2]-t,start[1]-LOW-1,start[0]-l]
 while todo:
  u,h,v=todo.popleft()
  for x,z in [(u+1,v),(u-1,v),(u,v+1),(u,v-1)]:
   if not(l<x<r-1 and t<z<d-1):continue
   for y in [h,h-1,h+1]:
    if y<=LOW or not can[z-t,y-1-LOW,x-l]or (x,y,z)in vst:continue
    if y>h and not fl[v-t,h-LOW+2,u-l]&4:continue
    if y<h and not fl[z-t,h-LOW+1,x-l]&4:continue
    vst.add((x,y,z));todo.append((x,y,z))
 routes=[
 [(1716,69,z)for z in range(1326,1308,-1)]+[(x,69,1309)for x in range(1717,1719)]+[(x,70,1309)for x in range(1719,1722)]+[(1722,71,1309),(1722,70,1308),(1723,70,1308),(1724,71,1308),(1724,71,1307),(1724,71,1306),(1724,70,1305)],
 [(1720,70,z)for z in range(1283,1287)]+[(1720,69,1287),(1720,69,1288),(1720,69,1289),(1720,69,1290),(1720,70,1291)],
 [(x,70,1295)for x in range(1722,1727)],
 [(1714,69,1300),(1715,70,1300),(1716,70,1300),(1717,70,1300)],
 [(1721,70,z)for z in range(1303,1298,-1)]]
 result={}
 for j,(seq,name)in enumerate(zip(routes,('南桥上亭','北洞','屏前','西阶','西舌'))):
  lost=[p for p in seq if p not in vst]
  print(name,len(seq),len(lost),lost[:2])
  result[name]=dict(checked=len(seq),blocked=lost)
  assert not lost
 for x in (1724,1725):
  for z in (1306,1307,1308):
   assert NAME[a[z-t,70-LOW,x-l]]=='smooth_stone_slab'
   assert a[z-t,71-LOW:74-LOW,x-l].max()==0
   assert a[z-t,69-LOW,x-l]==WATER if z==1307 else SOLID[a[z-t,69-LOW,x-l]]
 faces=0
 for y in (69,68):
  wet={(x,z)for z in range(1270,1318)for x in range(1714,1735)if a[z-t,y-LOW,x-l]==WATER}
  print(y,len(wet),flush=True)
  assert wet and len(wet)==(115 if y==69 else 4)
  if y==68:assert wet=={(x,z)for x in [1731,1732]for z in [1313,1314]}
  flow=[min(wet)];seen=set()
  while flow:
   x,z=flow.pop()
   if (x,z)not in wet or (x,z)in seen:continue
   seen.add((x,z))
   for i,j,k in ((-1,0,0),(1,0,0),(0,0,-1),(0,0,1),(0,-1,0)):
    bid=NAME[a[z+k-t,y+j-LOW,x+i-l]]
    assert bid in ('water','andesite','smooth_stone','smooth_quartz','polished_deepslate','mossy_cobblestone','tuff'),(x,y,z,bid)
    faces+=1
    if j==0:flow.append((x+i,z+k))
  print('connected',len(seen),len(wet))
  assert seen==wet
  result['水槽 Y'+str(y)]=dict(blocks=len(wet),connected=len(seen))
 result['邻位实测']=faces
 print('faces',faces,flush=True)
 assert faces==595
 return result
if __name__=='__main__':
 if int(CACHE.name[5:])>=38:
  from rill38 import test
 r=test(CACHE/'grid')
 (ROOT/'tmp'/('audit'+CACHE.name[5:])/'rill.json').write_text(json.dumps(r,ensure_ascii=False,indent=1),'utf-8')
 print('PASS FinalRill')
