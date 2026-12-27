"""Local campus preview. Serve single shots on demand, retain the standalone tour."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import json
import os
import shutil
from urllib.parse import urlsplit, unquote

base=Path(__file__).resolve().parents[1]
pages={'/':'preview.html','/preview.html':'preview.html','/map':'战役地图.html','/map.html':'战役地图.html',
       '/play':'游玩版路线.html','/战役地图.html':'战役地图.html','/游玩版路线.html':'游玩版路线.html'}
pages.update({'/dist/'+v:v for v in list(pages.values())})
gallery=base/'docs'/'验证画面'
album={'/shots','/gallery','/实机巡览.html','/dist/实机巡览.html'}
# Whitelist the titles in the same manifest that builds the offline file.
images={}
stamp=None
movie='终南馆实录.mp4'
dorm='707实录.mp4'
clock_cut='钟下实录.mp4'
def byte_span(request,size):
    """Single interval including open-ended and suffix byte requests."""
    import re
    m=re.fullmatch(r'bytes=(\d{0,18})-(\d{0,18})',request.strip(),re.ASCII)
    if not m or not any(m.groups()) or size<1:return None
    a,b=m.groups()
    if not a:
        tail=int(b)
        return (max(0,size-tail),size-1) if tail else None
    start=int(a)
    end=min(size-1,int(b)) if b else size-1
    return (start,end) if start<=end else None

def route(url):
    global stamp,images
    path=unquote(urlsplit(url).path)
    if path in pages:
        return base/'dist'/pages[path],'text/html; charset=utf-8'
    if path in ('/movie','/'+movie,'/dist/'+movie):return base/'dist'/movie,'video/mp4'
    if path in ('/dorm','/707','/'+dorm,'/dist/'+dorm):return base/'dist'/dorm,'video/mp4'
    if path in ('/clock-cut','/'+clock_cut,'/dist/'+clock_cut):return base/'dist'/clock_cut,'video/mp4'
    if path in ('/suite','/docs/707套间.svg'):return base/'docs'/'707套间.svg','image/svg+xml'
    if path in album:
        if (gallery/'index.html').is_file() and (gallery/'chapters.json').is_file():
            page=gallery/'stream.html'
            return (page if page.is_file() else gallery/'index.html'),'text/html; charset=utf-8'
        return base/'dist'/'实机巡览.html','text/html; charset=utf-8'
    if path.endswith('.jpg'):
        manifest=gallery/'chapters.json'
        if not manifest.is_file():return None,None
        st=manifest.stat().st_mtime_ns
        if st!=stamp:
            groups=json.loads(manifest.read_text('utf8'))
            images={'/'+k+'.jpg':gallery/(k+'.jpg') for row in groups for k in row[3] if Path(k).name==k}
            stamp=st
        return images.get(path),'image/jpeg'
    return None,None

class Reader(BaseHTTPRequestHandler):
    def answer(self,body):
        try:
            path,mime=route(self.path)
            if path is None or not path.is_file():return self.send_error(404)
            with path.open('rb') as f:
                info=os.fstat(f.fileno())
                tag=f'"{info.st_mtime_ns:x}-{info.st_size:x}"'
                if self.headers.get('If-None-Match')==tag:
                    self.send_response(304)
                    self.send_header('ETag',tag)
                    self.end_headers()
                    return
                length=info.st_size
                first=0
                movie_file=mime=='video/mp4'
                req=self.headers.get('Range') if movie_file else None
                if req and self.headers.get('If-Range',tag)==tag:
                    interval=byte_span(req,info.st_size)
                    if interval is None:
                        self.send_response(416)
                        self.send_header('Content-Range',f'bytes */{info.st_size}')
                        self.send_header('Content-Length','0')
                        self.end_headers()
                        return
                    first,last=interval
                    length=last-first+1
                    self.send_response(206)
                    self.send_header('Content-Range',f'bytes {first}-{last}/{info.st_size}')
                else:
                    self.send_response(200)
                if movie_file:self.send_header('Accept-Ranges','bytes')
                self.send_header('Content-Type',mime)
                self.send_header('Content-Length',str(length))
                self.send_header('Cache-Control','private, no-cache')
                self.send_header('ETag',tag)
                self.send_header('X-Content-Type-Options','nosniff')
                self.end_headers()
                if body:
                    if not movie_file:return shutil.copyfileobj(f,self.wfile,256*1024)
                    f.seek(first)
                    while length:
                        data=f.read(min(256*1024,length))
                        if not data:break
                        self.wfile.write(data)
                        length-=len(data)
        except (BrokenPipeError,ConnectionResetError,ConnectionAbortedError):
            return
        except FileNotFoundError:
            return self.send_error(404)
    def do_HEAD(self):self.answer(False)
    def do_GET(self):self.answer(True)
    def log_message(self,*args):pass
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--port',type=int,default=8177)
    args=p.parse_args()
    try:s=ThreadingHTTPServer(('127.0.0.1',args.port),Reader)
    except OSError:s=ThreadingHTTPServer(('127.0.0.1',0),Reader)
    state=base/'build'/('preview-port.txt' if args.port==8177 else f'preview-{args.port}.txt')
    state.parent.mkdir(exist_ok=True,parents=True)
    state.write_text(str(s.server_port)+' '+str(os.getpid()),'ascii')
    print('http://127.0.0.1:'+str(s.server_port)+'/')
    try:s.serve_forever()
    except KeyboardInterrupt:pass
    finally:s.server_close()
