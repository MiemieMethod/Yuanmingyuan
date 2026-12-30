"""绮春园东南。仅接纵沟上两道收腰，保留横河三跨及水床。"""
from hashlib import sha256
from struct import pack

# 中心 X、Z，西起与东止。行宽随既有弯岸展肩，不按路面重裁河槽。
SITES = ((4028, 3470, 4006, 4053), (4014, 3505, 3993, 4036))
BEFORE = ('eb7fc02ad8d7c47c88e6067545baef1fd623d7f38ef99dd7e32097437b0885af', '912d5bd6e565cd280721374d6c932be504ac6b5bb4d68e46fa8d68b3f7957b78')
AFTER = ('c65dd17c76ee0f4f17b0d3f85ea137c9e517f1b3d5acadd966798666366e825e', '77f478f0142dabc557cfd63b9029fb94854876ec71e60447b8ad544fee10d4d0')
BRICK, STONE, CUT, HALF = 6538, 6, 7, 11126


def section(read, site):
    cx, cz, west, east = site
    result = {}
    for dz in range(-3, 4):
        z = cz + dz
        water = [i for i in range(west, east + 1) if read(i, 65, z) == 80]
        if not water or water != list(range(min(water), max(water)+1)):
            raise ValueError(('R189 water', site, z))
        left, right = min(water), max(water)
        for x in range(west, east + 1):
            dist = max(left-x, x-right)  # 岸上从 1 起，水中从 0 向下
            d = abs(x-cx)
            edge = abs(dz)
            if edge == 3 and not 1 <= dist <= 4:
                continue
            if edge == 2 and min(x-west, east-x) < 2:
                continue
            if dist > 0:
                # 以原岸承托，草皮下收土，两堍嵌岸，不向水中占格。
                if read(x, 66, z) == 9:
                    result[x, 66, z] = 10
                if dist <= 3:
                    result[x, 67, z] = BRICK
                elif read(x, 67, z) in (0, 9, 10, 2005, 2006, 2075):
                    result[x, 67, z] = STONE
                result[x, 68, z] = (BRICK if edge == 3 or dist == 1 else
                                    CUT if dist <= 5 or (x+z) % 3 == 0 else STONE)
                result[x, 69, z] = HALF if edge == 3 else 0
                continue
            # 水上短跨随岸收脚。上行、下行各两处半级，中净三格。
            if dist >= -2:
                result[x, 67, z] = BRICK
            if d >= 3:
                result[x, 68, z] = BRICK if edge == 2 else (STONE if d <= 4 else CUT)
            if d <= 4:
                result[x, 69, z] = BRICK if edge == 2 else CUT
                if edge == 2:
                    result[x, 70, z] = HALF
            elif d <= 6:
                result[x, 69, z] = BRICK if edge == 2 else HALF
            elif edge == 2:
                result[x, 69, z] = HALF
    return result


def signature(read, site):
    _, cz, west, east = site
    return sha256(b''.join(pack('<H', read(x, y, z))
                           for z in range(cz-3, cz+4)
                           for y in range(64, 73)
                           for x in range(west, east+1))).hexdigest()


def apply(A, LOW, *, ox=0, oz=0, book=None):
    def read(x, y, z):
        pos = z-oz, y-LOW, x-ox
        if any(i < 0 or i >= n for i, n in zip(pos, A.shape)):
            raise ValueError(('R189 bounds', x, y, z))
        return int(A[pos])

    queue = {}
    for site, before, after in zip(SITES, BEFORE, AFTER):
        sig = signature(read, site)
        if sig == after:
            continue
        if sig != before:
            raise ValueError(('R189 conflict', site, sig))
        diff = section(read, site)
        queue.update({p: v for p, v in diff.items() if v != read(*p)})
        if signature(lambda *p: diff.get(p, read(*p)), site) != after:
            raise ValueError(('R189 output', site))
    for (x, y, z), v in queue.items():
        A[z-oz, y-LOW, x-ox] = v
        if book is not None:
            book.append([x, y, z, v])
    return len(queue)
