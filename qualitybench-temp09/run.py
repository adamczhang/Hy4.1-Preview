import argparse, datetime, fcntl, hashlib, json, os, pathlib, subprocess, threading, time, urllib.request, urllib.error, uuid
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from collections import defaultdict
import statistics
ROOT=pathlib.Path('private-run-temp09').resolve(); ROOT.mkdir(mode=0o700,exist_ok=True)
REPO=ROOT.parent/'qb-hy41'
OUT=ROOT/'results'
LOG=None
RESP=ROOT/'response_checkpoints'; RESP.mkdir(exist_ok=True,mode=0o700)
replay_pool=defaultdict(list)
STATUS=None
UPSTREAM='https://eval.hunyuan.tencent.com/openapi/v2/data/chat/completions'
MODELS=['hy4-flash','hy4-flash-dev-1215']
PRICE={'uncached_input_per_million':0.07,'cached_input_per_million':0.003,'output_per_million':0.281,'currency':'USD','source':'https://indonesia.tencentcloud.com/document/product/1300/78937','note':'Public Hy4 Flash tariff; Tencent Hy4.1 repo states same price. Implied production cost, not actual evaluation account billing.'}
TASKS=['bfcl','ifeval','gsm8k','mmlu_pro','needle','humaneval','mbpp','lcb']
KEY=os.environ.pop('HY_API_KEY',None)
if not KEY: raise SystemExit('HY_API_KEY is required in private process environment')
lock=threading.Lock()
stage={'task':'preflight','model':None}
health={'429':0,'auth_fail':0,'consecutive_fail':0}
def utc(): return datetime.datetime.now(datetime.timezone.utc).isoformat()
def record(d):
    with lock:
        with LOG.open('a') as f: f.write(json.dumps(d,separators=(',',':'))+'\n')
        if d['status'] in (401,403): health['auth_fail']+=1
        if d['status']==429: health['429']+=1
        health['consecutive_fail']=0 if d['status']==200 else health['consecutive_fail']+1
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs): return None
class H(BaseHTTPRequestHandler):
    protocol_version='HTTP/1.1'
    def log_message(self,*args): pass
    def j(self,status,value):
        body=json.dumps(value).encode(); self.send_response(status); self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(body)));self.send_header('Connection','close');self.end_headers();self.wfile.write(body);self.close_connection=True
    def do_GET(self):
        if self.path=='/v1/models':
            self.j(200,{'object':'list','data':[{'id':m,'object':'model','owned_by':'configured-eval-route'} for m in MODELS]})
        else:self.j(404,{'error':{'message':'Unsupported local route'}})
    def do_POST(self):
        if self.path!='/v1/chat/completions': return self.j(404,{'error':{'message':'Unsupported local route'}})
        try:
            n=int(self.headers.get('Content-Length',0)); assert 0<n<16*1024*1024
            p=json.loads(self.rfile.read(n)); assert p.get('model') in MODELS
            templ=p.pop('chat_template_kwargs',None)
            if templ is not None:
                assert isinstance(templ,dict) and set(templ)=={'enable_thinking'} and isinstance(templ['enable_thinking'],bool)
                mode='high' if templ['enable_thinking'] else 'no_think'
                assert p.get('reasoning_effort',mode)==mode
                p['reasoning_effort']=mode
            assert p.get('reasoning_effort')=='high'
        except (ValueError,TypeError,AssertionError): return self.j(400,{'error':{'message':'Invalid or conflicting request'}})
        if health['auth_fail'] or health['consecutive_fail']>=12:
            return self.j(503,{'error':{'message':'Stopped by upstream failure guard'}})
        before=p.copy()
        p.update(temperature=0.9,top_p=1.0)
        pause=ROOT/'pause'
        if pause.exists(): time.sleep(max(0,pause.stat().st_mtime-time.time()))
        # Existing responses from a prior interrupted invocation can be consumed once per identical request.
        cache_key=hashlib.sha256(json.dumps([stage['task'],p],sort_keys=True).encode()).hexdigest()
        with lock:
            candidates=replay_pool.get(cache_key,[])
            prior=candidates.pop(0) if candidates else None
        if prior:
            with lock:
                with (ROOT/(MODELS[0]+'-replays.jsonl')).open('a') as f: f.write(json.dumps(dict(stage,utc=utc(),response=prior.name))+'\n')
            data=prior.read_bytes()
            self.send_response(200);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(data)));self.send_header('Connection','close');self.end_headers()
            self.wfile.write(data);self.close_connection=True
            return
        req=urllib.request.Request(UPSTREAM,json.dumps(p).encode(),{'Authorization':'Bearer '+KEY,'Content-Type':'application/json'},method='POST')
        wire=json.loads(req.data)
        assert wire==dict(before,temperature=0.9,top_p=1.0) and wire['reasoning_effort']=='high'
        t=time.monotonic()
        d={'started_utc':utc(),'stage':dict(stage),'model':p['model'],'status':0,'stream':bool(p.get('stream')),'max_tokens':p.get('max_tokens'),'reasoning_effort':p['reasoning_effort'],'seed':p.get('seed'),'temperature':wire['temperature'],'top_p':wire['top_p'],'original_temperature':before.get('temperature'),'original_top_p':before.get('top_p'),'body_sha256':hashlib.sha256(req.data).hexdigest(),'prompt_digest':hashlib.sha256(json.dumps(p.get('messages'),sort_keys=True).encode()).hexdigest(),'warmup':p.get('messages')==[{'role':'user','content':'Reply with the single word OK.'}],'first_byte_s':None,'usage':None,'finish_reason':None,'reported_model':None}
        buf=[];size=0
        try:
            with urllib.request.build_opener(NoRedirect()).open(req,timeout=1800) as r:
                d['status']=r.status; d['first_byte_s']=round(time.monotonic()-t,4)
                self.send_response(r.status);self.send_header('Content-Type',r.headers.get('Content-Type','application/json'));self.send_header('Connection','close');self.end_headers()
                while b:=r.read1(16384):
                    size+=len(b)
                    if size<=32*1024*1024:buf.append(b)
                    self.wfile.write(b);self.wfile.flush()
            if size<=32*1024*1024:
                raw=b''.join(buf)
                try:
                    events=[json.loads(raw)] if not p.get('stream') else [json.loads(x[6:]) for x in raw.decode().splitlines() if x.startswith('data: ') and x[6:]!='[DONE]']
                    for v in events:
                        if v.get('usage'):d['usage']=v['usage']
                        if v.get('model'):d['reported_model']=v['model']
                        for c in v.get('choices',[]):
                            if c.get('finish_reason'):d['finish_reason']=c['finish_reason']
                except (ValueError,TypeError):d['parse_error']=True
                if d.get('status')==200 and not p.get('stream') and not d.get('parse_error'):
                    # Durable raw provider JSON, private; no headers or bearer stored.
                    file=RESP/(cache_key+'-'+uuid.uuid4().hex+'.json')
                    temp=file.with_suffix('.tmp')
                    temp.write_bytes(raw);temp.chmod(0o600);temp.replace(file)
        except urllib.error.HTTPError as e:
            d['status']=e.code
            self.j(e.code,{'error':{'message':'Tencent upstream rejected request'}})
        except (BrokenPipeError,ConnectionResetError): d['status']=499
        except Exception:
            d['status']=502
            try: self.j(502,{'error':{'message':'Tencent upstream connection error'}})
            except OSError: pass
        finally:
            d['elapsed_s']=round(time.monotonic()-t,4);d['response_bytes']=size
            d['request_digest']=cache_key
            if d['status']==429 or d['status']>=500:
                pause.touch()
                until=time.time()+(30 if d['status']==429 else 5)
                os.utime(pause,(until,until))
            record(d);self.close_connection=True

def main():
    global MODELS,LOG
    cli=argparse.ArgumentParser()
    cli.add_argument('model', choices=MODELS)
    args=cli.parse_args()
    m=args.model
    MODELS=[m]
    LOG=ROOT/(m+'-requests.jsonl')
    guard=(ROOT/(m+'.lock')).open('a')
    fcntl.flock(guard,fcntl.LOCK_EX|fcntl.LOCK_NB)
    for path in sorted(RESP.glob('*.json'),key=lambda f:f.stat().st_mtime_ns):
        replay_pool[path.name.split('-')[0]].append(path)
    OUT.mkdir(exist_ok=True)
    env=dict(os.environ)
    env.pop('QUALITYBENCH_API_KEY',None)
    env['NO_PROXY']=env.get('NO_PROXY','')+',127.0.0.1,localhost'
    env['no_proxy']=env['NO_PROXY']
    tok=ROOT.parent/'tokenizers'/'Hy4.1-flash'
    assert hashlib.sha256((tok/'tokenizer.json').read_bytes()).hexdigest()=='2e3f3d22065c2be5765ce99ab2410411ae338b32ce809ea20dcdb61d00198e83'
    assert hashlib.sha256((tok/'tokenizer_config.json').read_bytes()).hexdigest()=='99454b593e1f893db010ab3d8968d32ff886e3711051e3e52243f0f6fc3b92dc'
    with ThreadingHTTPServer(('127.0.0.1',0),H) as server:
        threading.Thread(target=server.serve_forever,daemon=True).start()
        base='http://127.0.0.1:'+str(server.server_port)+'/v1'
        for task in TASKS:
            stage.update(task=task,model=m)
            cmd=['python3','-m','qualitybench','run','--endpoint',base,'--model',m,'--thinking','on','--thinking-max-tokens','32768','--tasks',task,'--concurrency','8','--no-probe','--yes','--skip-setup','--sandbox','docker','--tokenizer',str(tok),'--out',str(OUT/(m+'.json'))]
            subprocess.run(cmd,cwd=REPO,env=env,check=True)
        server.shutdown()
if __name__=='__main__': main()
