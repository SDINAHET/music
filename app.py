from flask import Flask, request, jsonify, send_from_directory
from pathlib import Path
from urllib.parse import urlparse
import subprocess, threading, uuid
app = Flask(__name__)
root = Path('/downloads')
jobs = {}
lock = threading.Lock()
@app.get('/')
def home():
    return send_from_directory('/app', 'index.html')
@app.post('/jobs')
def create():
    d = request.get_json() or {}
    url = d.get('url', '')
    p = urlparse(url)
    if p.scheme != 'https' or p.hostname not in ('youtube.com','www.youtube.com','m.youtube.com','youtu.be') or p.username or p.password:
        return jsonify(error='Lien YouTube HTTPS invalide'), 400
    fmt = d.get('format', 'mp3'); quality = d.get('quality', '0')
    if fmt not in ('mp3','wav','flac','m4a','mp4') or quality not in ('0','320K','256K','192K','128K'):
        return jsonify(error='Options invalides'), 400
    with lock:
        if any(j['state']=='running' for j in jobs.values()):
            return jsonify(error='Un téléchargement est déjà en cours'), 409
        ident = uuid.uuid4().hex
        folder = root / ident; folder.mkdir()
        jobs[ident] = {'state':'running','log':'','files':[]}
    args = ['yt-dlp','--ignore-config','--newline','--progress','--yes-playlist' if d.get('playlist') else '--no-playlist','--playlist-end','50','--embed-metadata','-P',str(folder),'-o','%(title).150B [%(id)s].%(ext)s']
    if fmt == 'mp4': args += ['-f','bv*[ext=mp4]+ba[ext=m4a]/b[ext=mp4]','--merge-output-format','mp4']
    else: args += ['-x','--audio-format',fmt,'--audio-quality',quality]
    if d.get('thumbnail') and fmt in ('mp3','m4a','mp4'): args += ['--embed-thumbnail']
    args += ['--',url]
    def run():
        j=jobs[ident]
        try:
            with subprocess.Popen(args,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,errors='replace') as proc:
                for line in proc.stdout: j['log']=(j['log']+line)[-16000:]
                code=proc.wait()
            j['files']=[f.name for f in folder.iterdir() if f.is_file() and f.suffix.lower()=='.'+fmt]
            j['state']='done' if code==0 else 'error'
        except Exception as e:
            j['log']+=str(e); j['state']='error'
    threading.Thread(target=run,daemon=True).start()
    return jsonify(id=ident)
@app.get('/jobs/<ident>')
def status(ident):
    return jsonify(jobs[ident]) if ident in jobs else (jsonify(error='Introuvable'),404)
@app.get('/files')
def files():
    return jsonify([{'id':p.parent.name,'name':p.name} for p in root.glob('*/*') if p.is_file() and p.suffix.lower() in ('.mp3','.wav','.flac','.m4a','.mp4') and jobs.get(p.parent.name,{}).get('state')!='running'])
@app.get('/download/<ident>/<path:name>')
def download(ident,name):
    if len(ident)!=32 or any(c not in '0123456789abcdef' for c in ident): return '',404
    return send_from_directory(root/ident,name,as_attachment=True)
if __name__=='__main__': app.run(host='0.0.0.0',port=8080,threaded=True)
