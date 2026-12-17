"""Renderização BANANA_PT a 60 Hz. Execute na raiz do repositório."""
import atexit, argparse, ctypes, hashlib, json, os, queue, shutil, subprocess as sp, threading, time
from http.server import HTTPServer, BaseHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlsplit,parse_qs
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
RENDER=ROOT/'studio/RenderVertical.luau'
FPS=60
SIZE=1920*1080*3

def config():
    ep=json.loads((ROOT/'episodios/BANANA_PT.json').read_text(encoding='utf8'))
    cuts=[]; dog=[]; n=0
    for shot in ep['planos']:
        cuts.append(n)
        dog.append(shot['camera']=='Banana_Snuffles')
        n+=round(shot['dur']*FPS)
    return dict(cuts=cuts,dog=dog,frames=n,zero=1.015,interval=.124,settle=1.15)

def missing(folder,cfg,redo):
    def stale(q):
        f=folder/f'{q:04}.bgr'
        return not f.exists() or f.stat().st_size!=SIZE
    flags=[stale(i) for i in range(cfg['frames'])]
    end=cfg['cuts'][1:]+[len(flags)]
    for i in redo:
        if not 1<=i<=len(end): raise ValueError('plano inválido')
        for q in range(cfg['cuts'][i-1],end[i-1]):flags[q]=True
    return flags

def encoder():
    import imageio_ffmpeg
    binary=imageio_ffmpeg.get_ffmpeg_exe()
    opt=['-c:v','h264_nvenc','-preset','p4','-rc','vbr','-cq','16','-b:v','0']
    test=sp.run([binary,'-v','error','-f','lavfi','-i','color=s=1080x1920:r=60','-frames:v','3',*opt,'-f','null','-'],capture_output=True)
    if test.returncode:return 'ffmpeg',['-c:v','libx264','-crf','16','-preset','veryfast']
    return binary,opt

def fit_window(hwnd):
    """Perfil 100% DPI com o Explorer à direita. Restaura até após Ctrl+C."""
    from ctypes import wintypes as wt
    ctypes.windll.shcore.SetProcessDpiAwareness(2)
    u=ctypes.windll.user32
    r=wt.RECT()
    if not u.GetWindowRect(hwnd,ctypes.byref(r)):
        raise RuntimeError('Janela não encontrada')
    maximized=u.IsZoomed(hwnd)
    minimized=u.IsIconic(hwnd)
    if minimized or maximized:
        u.ShowWindow(hwnd,4)
        u.GetWindowRect(hwnd,ctypes.byref(r))
    def restore():
        u.SetWindowPos(hwnd,0,r.left,r.top,r.right-r.left,r.bottom-r.top,1044)
        if maximized:u.ShowWindow(hwnd,3)
        if minimized:u.ShowWindow(hwnd,7)
    atexit.register(restore)
    if not u.SetWindowPos(hwnd,0,-3,-196,2104,1348,1044):
        raise RuntimeError('Não foi possível alinhar a janela')
    time.sleep(.8)

def main():
    import cv2
    from windows_capture import WindowsCapture
    p=argparse.ArgumentParser()
    p.add_argument('--hwnd',type=int,default=0)
    p.add_argument('--alinhar',action='store_true')
    p.add_argument('--cena',type=Path,required=True)
    p.add_argument('--audio',type=Path,required=True)
    p.add_argument('--saida',type=Path,required=True)
    p.add_argument('--plano',type=int,action='append',default=[])
    p.add_argument('--versao',default='1',help='Altere ao editar mapa, luz ou personagens')
    a=p.parse_args()
    start=time.perf_counter()
    scene=a.cena.read_bytes()
    cfg=config()
    if json.loads(scene)['episodio']!='BANANA_PT':raise ValueError('Cena incompatível')
    key=hashlib.sha256(scene+RENDER.read_bytes()+json.dumps(cfg).encode()+a.versao.encode()).hexdigest()[:16]
    folder=ROOT/'saida/cache60'/key
    folder.mkdir(parents=True,exist_ok=True)
    cfg['need']=missing(folder,cfg,a.plano)
    if shutil.disk_usage(folder).free<SIZE*sum(cfg['need'])+200000000:raise OSError('Pouco espaço')
    if not a.audio.is_file():raise FileNotFoundError(a.audio)
    pending=[i for i,b in enumerate(cfg['need']) if b]
    u=ctypes.windll.user32
    title=ctypes.create_unicode_buffer(1024)
    u.GetWindowTextW(a.hwnd,title,1024)
    if pending and not any(n in title.value for n in ['BananaTeste.rbxlx','BANANA_PT.rbxlx','BANANA_PT_Studio.rbxlx']):raise ValueError('Janela incorreta')
    if pending and a.alinhar:fit_window(a.hwnd)
    a.saida.parent.mkdir(parents=True,exist_ok=True)
    ff,opts=encoder()
    tmp=a.saida.with_suffix('.part.mp4')
    font=folder/'arialbd.ttf'
    if not font.exists():shutil.copyfile(Path(os.environ['WINDIR'])/'Fonts/arialbd.ttf',font)
    filters=['transpose=cclock']
    for txt,size,y,color in [('Deixa eu comer',96,114,'white'),('minha banana em paz!',85,224,'yellow')]:
        filters.append(f"drawtext=fontfile=arialbd.ttf:text='{txt}':fontsize={size}:fontcolor={color}:borderw=7:bordercolor=black:x=(w-tw)/2:y={y}:enable='lt(t,2.8)'")
    args=[ff,'-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','60','-i','-','-i',str(a.audio.resolve()),'-map','0:v','-map','1:a','-vf',','.join(filters),*opts,'-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-af','apad','-t',str(cfg['frames']/FPS),'-movflags','+faststart',str(tmp.resolve())]
    # Reutiliza o vídeo validado quando só a mixagem mudou.
    compressed=folder/'video.mp4'
    stamp=folder/'assinatura.txt'
    def signature():
        digest=hashlib.sha256(str((filters,opts)).encode())
        for i in range(cfg['frames']):
            info=(folder/f'{i:04}.bgr').stat()
            digest.update(f'{i}:{info.st_size}:{info.st_mtime_ns};'.encode())
        return digest.hexdigest()
    if not pending and compressed.exists() and stamp.exists() and stamp.read_text()==signature():
        print('Vídeo validado em cache. Atualizando áudio.')
        sp.run([ff,'-v','error','-y','-i',str(compressed),'-i',str(a.audio),'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-af','apad','-t',str(cfg['frames']/FPS),'-movflags','+faststart',str(tmp)],check=True)
        validate(tmp,cfg,folder,False)
        tmp.replace(a.saida)
        print(f'MP4 pronto em {time.perf_counter()-start:.3f} s')
        return
    proc=sp.Popen(args,cwd=folder,stdin=sp.PIPE)
    jobs=queue.Queue(5)
    failures=[]
    def encode():
        try:
            for i,new in enumerate(cfg['need']):
                f=folder/f'{i:04}.bgr'
                if new:
                    data=jobs.get()
                    if data is None:return
                    temp=f.with_suffix('.partial')
                    temp.write_bytes(data)
                    temp.replace(f)
                else:data=f.read_bytes()
                proc.stdin.write(data)
        except Exception as e:failures.append(e)
        finally:proc.stdin.close()
    thread=threading.Thread(target=encode,daemon=True)
    thread.start()
    status=folder/'progresso.txt'
    def note(msg):
        status.write_text(f'{time.perf_counter()-start:.3f} {msg}',encoding='utf8')
        print(status.read_text(encoding='utf8'),flush=True)
    note(f'{opts[1]} {len(pending)} pendentes')
    if pending:
        cap=WindowsCapture(window_hwnd=a.hwnd,cursor_capture=False)
        want=threading.Event()
        shots=queue.Queue(1)
        @cap.event
        def on_frame_arrived(frame,control):
            if want.is_set():
                want.clear()
                pic=frame.frame_buffer[196:1276,3:1923,:3]
                shots.put_nowait(np.ascontiguousarray(pic))
        @cap.event
        def on_closed():failures.append(RuntimeError('Studio fechado'))
        ctl=cap.start_free_threaded()
        class API(BaseHTTPRequestHandler):
            def log_message(self,*args):pass
            def reply(self,b):
                self.send_response(200);self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
            def do_GET(self):
                if self.path=='/dados':self.reply(scene)
                elif self.path=='/config':self.reply(json.dumps(cfg).encode())
                else:self.send_error(404)
            def do_POST(self):
                try:
                    url=urlsplit(self.path)
                    if url.path=='/fim' and not pending:
                        self.server.done=True
                    elif url.path=='/frame':
                        i=int(parse_qs(url.query)['i'][0])
                        if not pending or i!=pending[0]:raise ValueError('ordem')
                        if failures:raise failures[0]
                        if not self.server.first:self.server.first=time.perf_counter()
                        for attempt in range(8):
                            if u.IsIconic(a.hwnd):
                                u.ShowWindow(a.hwnd,4)
                                u.SetWindowPos(a.hwnd,0,-3,-196,2104,1348,1044)
                                time.sleep(1)
                            want.set()
                            pic=shots.get(timeout=4)
                            if pic.shape!=(1080,1920,3):raise ValueError(str(pic.shape))
                            sample=pic[::13,::13]
                            if sample.std()<3 or sample[-8:].std()<2:raise ValueError('Imagem vazia')
                            sig=hashlib.blake2s(sample.tobytes()).digest()
                            if sig!=self.server.prev:break
                        else:raise ValueError('Quadro congelado '+str(i))
                        self.server.prev=sig
                        jobs.put(pic.tobytes(),timeout=120)
                        if i in cfg['cuts'] or i%100==0 or i==1199:
                            cv2.imwrite(str(folder/f'check{i}.jpg'),cv2.resize(cv2.rotate(pic,cv2.ROTATE_90_COUNTERCLOCKWISE),(270,480)))
                            note(f'quadro {i}')
                        pending.pop(0)
                    else:raise ValueError('rota')
                    self.reply(b'ok')
                except Exception as e:
                    note(repr(e));self.reply(str(e).encode());self.server.done=True
        with HTTPServer(('127.0.0.1',8767),API) as srv:
            srv.done=False;srv.first=None;srv.prev=None;srv.timeout=240
            while not srv.done:
                tick=time.monotonic();srv.handle_request()
                if time.monotonic()-tick>230:break
        ctl.stop()
        if pending:
            jobs.put(None,timeout=5);thread.join(10);proc.wait(timeout=20)
            raise RuntimeError('Retome pelo mesmo comando')
        if not srv.done:raise RuntimeError('Confirmação final ausente')
        note(f'captura {time.perf_counter()-srv.first:.3f} s')
    thread.join()
    if proc.wait() or failures:raise RuntimeError(failures)
    validate(tmp,cfg,folder,True)
    tmp.replace(a.saida)
    note('MP4 pronto')
    stamp.unlink(missing_ok=True)
    sp.run([ff,'-y','-v','error','-i',str(a.saida),'-map','0:v','-c:v','copy','-an',str(compressed)],check=True)
    stamp.write_text(signature())

def validate(tmp,cfg,folder,check_frames):
    meta=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(tmp)]))['streams']
    v,s=meta
    if (v['width'],v['height'],int(v['nb_frames']),v['r_frame_rate'])!=(1080,1920,cfg['frames'],'60/1') or abs(float(v['duration'])-float(s['duration']))>1/FPS:raise ValueError('Falha no controle final')
    if not check_frames:return
    sp.run(['ffmpeg','-v','error','-xerror','-i',str(tmp),'-an','-f','framemd5','-y',str(folder/'video.md5')],check=True)
    hashes=[row.split(',')[-1].strip() for row in (folder/'video.md5').read_text().splitlines() if not row.startswith('#')]
    if len(hashes)!=cfg['frames'] or any(x==y for x,y in zip(hashes,hashes[1:])):
        raise ValueError('Quadros ausentes ou duplicados. Confira video.md5 e repita o plano.')

if __name__=='__main__':main()




