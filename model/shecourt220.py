"""舍卫城东路西垣中口挑檐。只在已核验的原位加改，兼容再次叠合。"""
import hashlib,json
CASES=[('west', '舍卫城东路北院双屋', 1922, 804)]
TABLE=[
 [1921, 72, 802, 0, 148],[1921, 73, 802, 0, 150],[1922, 73, 802, 0, 150],[1921, 74, 802, 0, 10324],
 [1922, 74, 802, 0, 10580],[1921, 73, 803, 0, 150],[1922, 73, 803, 0, 150],[1921, 74, 803, 0, 10324],
 [1922, 74, 803, 0, 10580],[1921, 73, 804, 0, 150],[1922, 73, 804, 0, 150],[1921, 74, 804, 0, 10324],
 [1922, 74, 804, 0, 10580],[1921, 73, 805, 0, 150],[1922, 73, 805, 0, 150],[1921, 74, 805, 0, 10324],
 [1922, 74, 805, 0, 10580],[1921, 72, 806, 0, 148],[1921, 73, 806, 0, 150],[1922, 73, 806, 0, 150],
 [1921, 74, 806, 0, 10324],[1922, 74, 806, 0, 10580]
]
DIGEST=['72a30a62fcfb00512c041fd8d0d917055ddd07d5a337a18a4cb34c07ffe79c5b', '85759b3811ff7dc47b03792ac85317be51431a3f9e01dcafce317ed736a391b0', '6cae6fa32ebf5a98a432d18b4385ff794e759fc036c3f3fedf77570a46b9da73']
def digest(rows):return hashlib.sha256(json.dumps(rows,separators=(',',':')).encode()).hexdigest()
def mark(A,low,ox=0,oz=0):
    h=hashlib.sha256()
    for x,y,z,w,n in TABLE:
        assert 0<=x-ox<A.shape[2] and 0<=z-oz<A.shape[0] and low<=y<low+A.shape[1]
        h.update(int(A[z-oz,y-low,x-ox]).to_bytes(2,'little'))
    return h.hexdigest()
def apply(A,low,ox=0,oz=0):
    assert digest(TABLE)==DIGEST[0]
    state=mark(A,low,ox,oz)
    if state==DIGEST[2]:return 0
    assert state==DIGEST[1],('合稿方块底稿与预期不符',state)
    assert all(A[z-oz,y-low,x-ox]==was for x,y,z,was,now in TABLE)
    for x,y,z,was,now in TABLE:A[z-oz,y-low,x-ox]=now
    assert mark(A,low,ox,oz)==DIGEST[2]
    return len(TABLE)
