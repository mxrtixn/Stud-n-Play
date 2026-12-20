"""Small, local-only HTTP runtime for the deadline edition.

Uses the same application functions and database as FastAPI. No third-party
Python packages are required for the standard learning features. Not a public
production server. Binds to loopback by default, or a trusted private LAN when explicitly enabled.
Never serves arbitrary disk paths.
"""
from __future__ import annotations
import asyncio, threading, socket, sqlite3, inspect, ipaddress, json, os, re, types, typing
from email.parser import BytesParser
from email.policy import default as email_policy
from http.cookies import CookieError, SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit, parse_qs

MISSING = object()
class HTTPException(Exception):
    def __init__(self, status_code, detail):
        self.status_code, self.detail = status_code, detail
        super().__init__(str(detail))
class Marker:
    def __init__(self, default=MISSING, **kw): self.default, self.kw = default, kw
class Dependency(Marker): pass
class CookieMarker(Marker): pass
class FileMarker(Marker): pass
class FieldMarker(Marker): pass

def Depends(fn): return Dependency(fn)
def Cookie(default=None): return CookieMarker(default)
def File(default=MISSING): return FileMarker(default)
def Field(default=MISSING, **kw): return FieldMarker(default, **kw)
def field_validator(*fields):
    def decorate(fn):
        fn.__fq_fields__ = fields
        return fn
    return decorate

def validate(value, typ, rules=None):
    rules = rules or {}
    origin = typing.get_origin(typ)
    if origin is typing.Literal:
        if value not in typing.get_args(typ): raise ValueError('Invalid selection.')
    elif origin is list:
        if not isinstance(value, list): raise ValueError('Expected a list.')
        value = [validate(x, typing.get_args(typ)[0]) for x in value]
    elif origin in (typing.Union, types.UnionType):
        for t in typing.get_args(typ):
            try: return validate(value,t,rules)
            except ValueError: pass
        raise ValueError('Invalid field value.')
    elif typ is int and type(value) is not int: raise ValueError('Expected integer.')
    elif typ is str and not isinstance(value,str): raise ValueError('Expected text.')
    elif typ is type(None) and value is not None: raise ValueError('Expected empty value.')
    if 'min_length' in rules and len(value)<rules['min_length']: raise ValueError(f"Minimum length is {rules['min_length']}.")
    if 'max_length' in rules and len(value)>rules['max_length']: raise ValueError(f"Maximum length is {rules['max_length']}.")
    return value

class BaseModel:
    def __init__(self, **data):
        for name,typ in typing.get_type_hints(type(self)).items():
            marker=getattr(type(self),name,MISSING)
            rules=marker.kw if isinstance(marker,FieldMarker) else {}
            default=marker.default if isinstance(marker,FieldMarker) else marker
            value=data.get(name,default)
            if value is MISSING and 'default_factory' in rules: value=rules['default_factory']()
            if value is MISSING: raise HTTPException(422,f'{name}: required.')
            try:
                value=validate(value,typ,rules)
                for attr,obj in vars(type(self)).items():
                    if name in getattr(obj,'__fq_fields__',()): value=getattr(type(self),attr)(value)
                value=validate(value,typ,rules)
            except ValueError as e: raise HTTPException(422,f'{name}: {e}') from None
            setattr(self,name,value)

class Response:
    def __init__(self, content=None, status_code=200, media_type=None):
        self.content,self.status_code,self.media_type,self.headers=content,status_code,media_type,[]
    def set_cookie(self,key,value,httponly=False,secure=False,samesite='lax',max_age=None,path='/'):
        c=SimpleCookie();c[key]=value;c[key]['path']=path;c[key]['httponly']=httponly;c[key]['secure']=secure;c[key]['samesite']=samesite
        if max_age is not None:c[key]['max-age']=max_age
        self.headers.append(('Set-Cookie',c[key].OutputString()))
    def delete_cookie(self,key,path='/'): self.set_cookie(key,'',max_age=0,path=path)
class Request: pass
class UploadFile:
    def __init__(self,data,content_type): self.data,self.content_type=data,content_type
    async def read(self,size=-1): return self.data if size<0 else self.data[:size]
class CORSMiddleware: pass
class FastAPI:
    def __init__(self,**kw): self.routes=[]
    def add_middleware(self,*a,**kw): pass
    def middleware(self,*a,**kw): return lambda fn:fn
    def route(self,method,path,status_code=200):
        pattern=re.compile('^'+re.sub(r'\{(\w+)\}',r'(?P<\1>[^/]+)',path)+'$')
        def add(fn): self.routes.append((method,pattern,status_code,fn));return fn
        return add
    def get(self,path,**kw): return self.route('GET',path,**kw)
    def post(self,path,**kw): return self.route('POST',path,**kw)

# dotenv parser for the project's simple KEY=value configuration.
def load_dotenv(path):
    if not Path(path).exists():return
    for line in Path(path).read_text(encoding='utf-8-sig').splitlines():
        match=re.fullmatch(r'\s*([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*?)\s*',line)
        if not match:continue
        key,value=match.groups()
        if len(value)>=2 and value[0]==value[-1] and value[0] in "\"'":value=value[1:-1]
        else:value=re.split(r'\s+#',value,1)[0]
        os.environ.setdefault(key,value)

class LocalHTTPServer(ThreadingHTTPServer):
    daemon_threads=True
    allow_reuse_address=os.name != "nt"
    request_queue_size=64
    def __init__(self,*args,**kwargs):
        self.slots=threading.BoundedSemaphore(32)
        self.tls_context=None
        super().__init__(*args,**kwargs)
    def server_bind(self):
        if os.name == 'nt':
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        super().server_bind()

    def get_request(self):
        sock,addr=super().get_request()
        sock.settimeout(12)
        return sock,addr
    def process_request(self,request,client_address):
        if not self.slots.acquire(blocking=False):
            try:
                if not self.tls_context:request.sendall(b'HTTP/1.0 503 Service Unavailable\r\nContent-Length: 0\r\nConnection: close\r\n\r\n')
            except OSError:pass
            self.shutdown_request(request);return
        try:super().process_request(request,client_address)
        except BaseException:self.slots.release();raise
    def process_request_thread(self,request,client_address):
        try:
            if self.tls_context:
                try:request=self.tls_context.wrap_socket(request,server_side=True)
                except OSError:self.shutdown_request(request);return
            super().process_request_thread(request,client_address)
        finally:self.slots.release()


PRIVATE_LANS = tuple(ipaddress.ip_network(cidr) for cidr in
                     ('10.0.0.0/8', '172.16.0.0/12', '192.168.0.0/16', '169.254.0.0/16'))


def private_lan_ip(value):
    try:
        addr = ipaddress.IPv4Address(value)
        return any(addr in network for network in PRIVATE_LANS)
    except (ValueError, TypeError):
        return False


def build_server(app, assets, port, *, lan=False, addresses=(), tls_context=None):
    assets=Path(assets)
    allowed_assets={'index.html','style.css','react.chunk.js','react-dom.chunk.js','runtime.js','api.js','app.js','stud-logo.png'}
    asset_cache={name:(assets/name).read_bytes() for name in allowed_assets if (assets/name).is_file()}
    scheme = 'https' if tls_context else 'http'
    hosts = {f'127.0.0.1:{port}', f'localhost:{port}'}
    if lan:
        hosts.update(f'{ip}:{port}' for ip in addresses if private_lan_ip(ip))
    class Handler(BaseHTTPRequestHandler):
        protocol_version='HTTP/1.0'
        server_version='StudNPlayLocal/5.1'
        def log_message(self,format,*args):
            if not self.path.startswith('/api/health'):super().log_message(format,*args)
        def reply(self,status,body,content_type,headers=()):
            self.send_response(status);self.send_header('Content-Type',content_type)
            self.send_header('Content-Length',str(len(body)));self.send_header('Cache-Control','no-store')
            self.send_header('X-Content-Type-Options','nosniff');self.send_header('Referrer-Policy','no-referrer')
            self.send_header('X-Frame-Options','DENY');self.send_header('Permissions-Policy','microphone=(self)')
            for k,v in headers:self.send_header(k,v)
            self.end_headers()
            if self.command != 'HEAD':
                try:self.wfile.write(body)
                except (BrokenPipeError,ConnectionResetError):pass
        def json_reply(self,status,value,headers=()):self.reply(status,json.dumps(value,ensure_ascii=False).encode('utf-8'),'application/json; charset=utf-8',headers)
        def do_HEAD(self):self.handle_call('GET')
        def do_GET(self):self.handle_call('GET')
        def do_POST(self):self.handle_call('POST')
        def handle_call(self,method):
            try:
                peer = self.client_address[0]
                if peer != '127.0.0.1' and not (lan and private_lan_ip(peer)):
                    raise HTTPException(403, 'Private LAN access only.')
                host = self.headers.get('Host', '').lower()
                if host not in hosts or (peer != '127.0.0.1' and host in (f'127.0.0.1:{port}', f'localhost:{port}')):
                    raise HTTPException(403, 'Use the LAN address printed by the launcher.')
                origin = self.headers.get('Origin')
                if origin and origin != f'{scheme}://{host}':
                    raise HTTPException(403, 'Forbidden origin.')
                url=urlsplit(self.path);path=url.path
                if method=='GET' and (path=='/' or path.startswith('/assets/')):
                    name='index.html' if path=='/' else path.removeprefix('/assets/')
                    if name not in allowed_assets:raise HTTPException(404,'Not found.')
                    file=assets/name
                    mime={'.html':'text/html','.js':'application/javascript','.css':'text/css','.png':'image/png'}.get(file.suffix,'application/octet-stream')
                    self.reply(200,asset_cache[name],mime if file.suffix=='.png' else mime+'; charset=utf-8');return
                for verb,pattern,status,fn in app.routes:
                    match=pattern.fullmatch(path)
                    if verb==method and match:break
                else:raise HTTPException(404,'Not found.')
                query={k:v[-1] for k,v in parse_qs(url.query).items()}
                cookie=SimpleCookie()
                try:cookie.load(self.headers.get('Cookie',''))
                except CookieError:cookie=SimpleCookie()
                body={};files={}
                if method=='POST':
                    if self.headers.get('Transfer-Encoding'):raise HTTPException(400,'Unsupported transfer encoding.')
                    try:length=int(self.headers.get('Content-Length','0'))
                    except ValueError:raise HTTPException(400,'Invalid request size.')
                    if not 0<=length<=9_000_000:raise HTTPException(413,'Request too large.')
                    self.connection.settimeout(20)
                    if not path.startswith('/api/voice/transcribe') and length>32_000:raise HTTPException(413,'Request too large.')
                    raw=self.rfile.read(length)
                    if len(raw)!=length:raise HTTPException(400,'Incomplete request.')
                    ct=self.headers.get('Content-Type','')
                    if ct.startswith('multipart/form-data'):
                        msg=BytesParser(policy=email_policy).parsebytes(('Content-Type: '+ct+'\r\nMIME-Version: 1.0\r\n\r\n').encode()+raw)
                        for part in msg.iter_parts():
                            name=part.get_param('name',header='content-disposition')
                            if name:files[name]=UploadFile(part.get_payload(decode=True),part.get_content_type())
                    elif raw:
                        try:body=json.loads(raw)
                        except Exception:raise HTTPException(400,'Invalid JSON.') from None
                        if not isinstance(body,dict):raise HTTPException(422,'Expected a JSON object.')
                response=Response()
                def arguments(f):
                    params=inspect.signature(f).parameters;hints=typing.get_type_hints(f);args={}
                    for name,param in params.items():
                        typ=hints.get(name);marker=param.default
                        if isinstance(marker,Dependency):args[name]=marker.default(**arguments(marker.default))
                        elif isinstance(marker,CookieMarker):args[name]=cookie[name].value if name in cookie else marker.default
                        elif typ is Response:args[name]=response
                        elif isinstance(marker,FileMarker):
                            if name not in files:raise HTTPException(422,'Audio upload required.')
                            args[name]=files[name]
                        elif inspect.isclass(typ) and issubclass(typ,BaseModel):args[name]=typ(**body)
                        else:
                            value=match.groupdict().get(name,query.get(name,marker))
                            if value is inspect.Parameter.empty:raise HTTPException(422,f'{name}: required.')
                            try:args[name]=validate(value,typ)
                            except ValueError as e:raise HTTPException(422,f'{name}: {e}') from None
                    return args
                result=fn(**arguments(fn))
                if inspect.isawaitable(result):result=asyncio.run(result)
                if isinstance(result,Response):
                    data=result.content if isinstance(result.content,bytes) else str(result.content or '').encode()
                    self.reply(result.status_code,data,result.media_type or 'text/plain',result.headers)
                else:self.json_reply(status,result,response.headers)
            except HTTPException as e:self.json_reply(e.status_code,{'detail':e.detail})
            except sqlite3.OperationalError as e:
                if 'locked' in str(e).lower() or 'busy' in str(e).lower():self.json_reply(503,{'detail':'Database is busy. Please retry in a moment.'})
                else:self.json_reply(500,{'detail':'Database operation failed. Check the host terminal.'})
            except (TimeoutError,ConnectionError):return
            except Exception as e:
                print('Local request failed:',type(e).__name__,flush=True)
                self.json_reply(500,{'detail':'Local server error. See the launcher terminal.'})
    server = LocalHTTPServer(('0.0.0.0' if lan else '127.0.0.1', port), Handler)
    server.tls_context=tls_context
    return server
