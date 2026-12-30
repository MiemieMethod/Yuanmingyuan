"""福海北岸两峰台东，studyN。只在横屋檐下与山坳原石之间收脚，不给岸记系名。"""
from blockstates import sid, string


def apply(A, low, ox=0, oz=0):
    edits = {}

    def put(x, y, z, old, new):
        k = z-oz, y-low, x-ox
        if not all(0 <= v < d for v, d in zip(k, A.shape)):
            raise ValueError(('R180 window', x, y, z))
        code = int(A[k])
        if k in edits or sid(old) != code:
            raise ValueError(('R180 anchor', x, y, z, string(code, False), old))
        edits[k] = sid(new)

    # 绢本31右缘，西门踏石向外散收，东窗细木槛下为深灰横缝。
    # 原三列上阶及偏门到短屋的横路全留。散石仅接西梢半级。
    put(2680, 69, 745, 'air', 'andesite_slab')
    for x in range(2686, 2690):
        put(x, 70, 741, 'stone_bricks', 'deepslate_bricks')
        put(x, 71, 741, 'polished_andesite', 'stripped_spruce_log[axis=x]')

    # 样1203与书00005462，南开口，亭后回抱，两翼碎笔沿山转折。
    # 石只从实地起。最上层用半石收边，北弯随原山升起，西肩留缝。
    palette = {'a':'andesite', 's':'stone', 't':'tuff', 'c':'cobblestone',
               'm':'mossy_cobblestone', 'h':'andesite_slab',
               'f':'mossy_cobblestone_slab', 'r':'cobblestone_slab'}

    def rock(x, z, y, bed, layers):
        for i, token in enumerate(layers):
            put(x, y+i, z, bed if not i else 'air', palette[token])

    turf = 'grass_block'
    for x, z, y, bed, layers in (
        (2783, 676, 68, turf, 'ta'),
        (2784, 676, 69, 'andesite', 'tsh'),
        (2785, 676, 70, 'andesite', 'scat'),
        (2786, 676, 70, 'andesite', 'tamr'),
        (2787, 676, 71, 'andesite', 'sah'),
        (2788, 676, 72, 'andesite', 'th'),
        (2785, 677, 69, turf, 'st'),
        (2786, 677, 70, turf, 'am'),
        (2787, 677, 71, turf, 'th'),
        (2786, 675, 72, 'andesite', 'sac'),
        (2787, 675, 72, turf, 'tssaf'),
        (2788, 675, 73, 'andesite', 'camh'),
        (2789, 675, 74, turf, 'tm'),
        (2786, 674, 72, 'andesite', 'tch'),
        (2787, 674, 73, 'mossy_cobblestone', 'ascr'),
        (2788, 674, 73, 'andesite', 'tsah'),
        (2789, 674, 74, turf, 'car'),
    ):
        rock(x, z, y, bed, layers)

    # 两翼原石间的直落土芯和台外片石。两道东西横缝保留半级通行。
    for x, z, layers in (
        (2778, 679, 'tasc'), (2779, 679, 'amh'), (2779, 680, 'sth'),
        (2779, 686, 'sh'), (2780, 686, 'tf'),
        (2779, 687, 'a'), (2780, 687, 'th'), (2781, 688, 'th'),
        (2781, 691, 'scm'), (2781, 692, 'af'), (2780, 693, 'sh'),
        (2792, 690, 'tar'), (2793, 690, 'scaf'),
        (2793, 691, 'th'), (2794, 691, 'af'),
        (2792, 692, 'sr'), (2793, 692, 'ams'), (2794, 693, 'ts'),
        (2791, 694, 'af'), (2791, 695, 't'),
    ):
        rock(x, z, 68, turf, layers)
    # 南口台脚原高出两翼地坪一整格，仅在阶旁各收两片半石。
    # 这是顺应地形的游戏处理。三列旧踏面保持原状。
    for x, z, layers in ((2784,689,'sr'), (2784,690,'ah'),
                         (2788,690,'th'), (2788,691,'af')):
        rock(x, z, 68, turf, layers)
    # 原丘覆土在这几列直顶明石，侧面露出绿带和上下两层土。
    # 仅包露在外面的石脚，草缝与内土保留，顶部形状不变。
    for x, z, y, layers in (
        (2778,674,69,'t'), (2779,674,69,'a'), (2777,675,69,'ts'),
        (2777,676,69,'ac'), (2780,676,69,'s'), (2777,677,69,'st'),
        (2779,677,69,'ca'), (2777,678,69,'ta'), (2778,678,69,'sc'),
        (2778,680,69,'am'), (2777,681,69,'sta'), (2779,681,69,'st'),
        (2777,682,69,'sca'), (2780,682,69,'at'), (2777,683,69,'tsc'),
        (2780,683,69,'tm'), (2778,684,69,'ats'), (2780,684,69,'sa'),
        (2779,685,69,'tmc'), (2780,685,69,'st'), (2780,688,69,'at'),
        (2779,689,69,'ts'), (2781,689,69,'ma'), (2778,690,69,'act'),
        (2781,690,69,'sa'), (2779,692,69,'at'), (2780,692,70,'c'),
        (2795,689,69,'s'), (2792,693,69,'a'), (2794,694,69,'c'),
        (2792,695,69,'m'), (2793,695,69,'t'), (2794,695,69,'a'),
    ):
        for j, token in enumerate(layers):
            put(x, y+j, z, turf if j == len(layers)-1 else 'dirt', palette[token])
    for k, value in edits.items():
        A[k] = value
    return len(edits)
