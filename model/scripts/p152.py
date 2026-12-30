"""只读检查《圆明园的故事》文件尾部，区分页树声明、实际页对象和图像码流。"""
import json,hashlib,re,sys
from pathlib import Path
from research import SRC,D,pdf
f=SRC/D[152]['档案']
assert '圆明园的故事' in f.name
b=f.read_bytes()
end=len(b.rstrip(bytes(1)))
pages=list(re.finditer(rb'(\d+)\s+0\s+obj\s*<<[^>]{0,300}?/Type\s*/Page\b',b))
pages2=list(re.finditer(rb'/Type\s*/Page\b',b))
images=list(re.finditer(rb'/Subtype\s*/Image\b',b))
doc=pdf(152)
obj=list(re.finditer(rb'(?m)^(\d+) 0 obj\b',b))
t=b[b.rfind(b'684 0 obj'):]
assert len(pages2)==len(images)==227 and doc.page_count==296 and b'684 0 obj' in t
assert b'/DCTDecode' in t[:256] and bytes.fromhex('FFD8FF') in t[:256]
offset=t.index(bytes.fromhex('FFD8FF'))
raw=t[offset:].rstrip(bytes(1))
print(t[:offset],doc.xref_length(),len(obj),len(pages),len(raw),end,len(b)-end)
assert not raw.endswith(bytes.fromhex('FFD9')) and b'endstream' not in raw and not any(b[end:])
r={'资料号':152,'文件':f.name,'原件SHA256':hashlib.sha256(b).hexdigest(),'文件字节':len(b),'尾部连续零起始偏移':end,'尾部连续零字节':len(b)-end,
'页树所列':doc.page_count,'页对象标记数':len(pages2),'图像对象标记数':len(images),'最后图像对象':684,'最后JPEG片段字节':len(raw),
'说明':'最后一幅图像码流缺少末尾标志，页 227 只使用残损前可核的部分。其后至文件末尾连续为零，未见文件页 228 至 296 的页对象和图像。原件未改写，交叉材料单独记出处。'}
Path(sys.argv[1]).write_text(json.dumps(r,ensure_ascii=False,indent=2),'utf8')
