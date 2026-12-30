"""Loopback-only QA server for exported local guide. No source scans or project access."""
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
import threading,sys,time,re
from urllib.parse import unquote,urlsplit
ROOT=Path(__file__).resolve().parent.parent
stage=sys.argv[1]
assert re.fullmatch(r'\d+',stage)
D=(ROOT/'tmp'/('guide'+stage)).resolve()
assert (D/'三园漫游.html').is_file()
class Guard(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
    def translate_path(self,path):
        loc=unquote(urlsplit(path).path)
        if loc=='/':loc='/三园漫游.html'
        if not re.fullmatch(r'/(?:三园八线\.(?:html|csv)|双本对读\.html|存疑八景\.html|三段步行\.html|画本/[sw]\d{2}\.(?:webp|png)|刻漏钟盘\.png|匾额图录\.html|匾额/\d{3}\.(?:webp|png)|三园漫游\.html|atlas\.(?:css|js)|around\.js|舆图\.js|底图/(?:林木|形胜)\.(?:webp|jpg)|图册/[\w.-]+\.webp|地物/\d{4}\.webp|全景/\d{3}\.js|大观图/(?:西壁大观图\.png|(?:wood|daguan[012])\.webp))',loc):return str(D/'none')
        p=(D/loc[1:]).resolve()
        return str(p)if p.is_relative_to(D)and p.is_file()else str(D/'none')
    def end_headers(self):
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Content-Type-Options','nosniff')
        super().end_headers()
    def list_directory(self,path):self.send_error(404)
label=sys.argv[3]if len(sys.argv)>3 else ''
assert re.fullmatch('[A-Za-z0-9]*',label)
token=ROOT/'tmp'/('end-preview'+stage+label)
server=ThreadingHTTPServer(('127.0.0.1',int(sys.argv[2])),Guard)
server.timeout=1
then=time.time()
print('QA',server.server_address,flush=True)
while not any(x.exists() for x in (ROOT/'PAUSE',token))and time.time()-then<5400:
    server.handle_request()
server.server_close()
