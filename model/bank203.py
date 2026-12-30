"""样1203 藻园门外西沟东岸单墙，随地势三落。只取马圈南树至南段树前。
不在北端的旧走道上接墙，不据界外短框立门。仅在 studyQ 对应合成阶段运行。
"""
NAME = '藻园门外西沟东岸纵墙'
CENTER = (68,2736)
CASES = [('enclosure', NAME, 68, 2604+31*i) for i in range(9)]
CASES.append(('enclosure', NAME, 37, 2830))
# 按原草面局部落步。先从堤面往东下到墙西，再北上。东脚另有三处。
STEPS = ((35,68,2830),(48,67,2830),(61,66,2830),
         (63,66,2698),(63,67,2608),(63,68,2593),
         (72,68,2594),(72,67,2609),(74,66,2628))
# 旧草花随墙横移一格，避原有植被。值为旧状态，朝东让位的列另列。
PLANTS = {2599:2006,2611:2006,2623:2006,2643:2006,
          2670:2005,2674:2005,2677:2005,2689:2005,2710:2006,
          2718:2005,2722:2005,2725:2005,2738:2005,2742:2077,
          2765:2075,2780:2005,2781:2006,2784:2005,2839:2005,
          2843:2006,2854:2005}

def grade(z):
    return 68 - (z>=2594) - (z>=2609) - (z>=2667)

def blocks():
    brick, body, tile, cap = 6538, 9224, 23274, 23358
    for z in range(2589,2864):
        h=grade(z)
        # 一格砖脚埋入草顶，墙面和出檐沿用双门东座南回墙。
        yield 68,h,z,9,brick
        yield 68,h+1,z,PLANTS.get(z,0),brick
        for j in range(2,5):
            yield 68,h+j,z,0,brick if z in (2589,2863) else body
        yield 68,h+5,z,0,tile
        yield 68,h+6,z,0,cap
        for x in (67,69):
            yield x,h+5,z,0,cap
        if z in PLANTS:
            x=69 if z in (2670,2718,2780,2843) else 67
            yield x,h+1,z,0,PLANTS[z]
    for x,y,z in STEPS:
        yield x,y-1,z,9,10
        yield x,y,z,0,13998

def apply(A,low,ox=0,oz=0):
    pending=[]
    for x,y,z,old,new in blocks():
        k=(z-oz,y-low,x-ox)
        if any(i<0 or i>=n for i,n in zip(k,A.shape)):
            raise IndexError((NAME,x,y,z))
        v=int(A[k])
        if v==new:
            continue
        if v!=old:
            raise ValueError((NAME,x,y,z,old,v))
        pending.append((k,new))
    for k,v in pending:
        A[k]=v
    return len(pending)
