import csv, io, sqlite3, subprocess, platform, re
from pathlib import Path
from datetime import datetime, timezone
from flask import Flask, render_template, request, redirect, url_for, Response, abort
app = Flask(__name__)
app.config['DATABASE'] = str(Path(__file__).parent / 'instance' / 'network.sqlite')
DEVICES = [('Core Router',2),('Core Switch',4),('Web Server',12),('Database',8),('Access Point',185),('Backup Server',None)]
def status(ms):
    return 'Offline' if ms is None else 'Warning' if ms >= 100 else 'Online'
def connect():
    Path(app.config['DATABASE']).parent.mkdir(parents=True,exist_ok=True)
    db=sqlite3.connect(app.config['DATABASE']); db.row_factory=sqlite3.Row
    db.execute('CREATE TABLE IF NOT EXISTS readings (id INTEGER PRIMARY KEY, stamp TEXT, name TEXT, latency REAL, mode TEXT)')
    return db

def record(mode):
    values=DEVICES if mode=='demo' else [('Local computer',ping_local())]
    with connect() as db:
        db.executemany('INSERT INTO readings(stamp,name,latency,mode) VALUES(?,?,?,?)',[(datetime.now(timezone.utc).isoformat(timespec='seconds'),n,m,mode) for n,m in values])

def ping_local():
    try:
        p=subprocess.run(['ping','-n' if platform.system()=='Windows' else '-c','1','127.0.0.1'],capture_output=True,text=True,timeout=5)
        match=re.search(r'time\s*[=<]\s*([\d.]+)\s*ms',p.stdout,re.I)
        return float(match.group(1)) if p.returncode==0 and match else None
    except (OSError,subprocess.TimeoutExpired): return None

@app.get('/')
def dashboard():
    mode=request.args.get('mode','demo')
    if mode not in ('demo','local'): abort(400)
    with connect() as db:
        rows=db.execute('SELECT * FROM readings WHERE mode=? AND id IN (SELECT MAX(id) FROM readings WHERE mode=? GROUP BY name) ORDER BY id',(mode,mode)).fetchall()
    if not rows:
        record(mode)
        return redirect(url_for('dashboard',mode=mode))
    with connect() as db:
        history=db.execute('SELECT * FROM readings WHERE mode=? ORDER BY id DESC LIMIT 60',(mode,)).fetchall()
    counts={s:sum(status(r['latency'])==s for r in rows) for s in ('Online','Warning','Offline')}
    return render_template('dashboard.html',rows=rows,counts=counts,status=status,history=history,mode=mode)
@app.post('/check')
def check():
    mode=request.form.get('mode','demo')
    if mode not in ('demo','local'): abort(400)
    record(mode)
    return redirect(url_for('dashboard',mode=mode))
@app.get('/export')
def export():
    mode=request.args.get('mode','demo')
    if mode not in ('demo','local'): abort(400)
    out=io.StringIO(); w=csv.writer(out); w.writerow(['UTC','Device','Latency ms','Status','Mode'])
    with connect() as db:
        for r in db.execute('SELECT * FROM readings WHERE mode=? ORDER BY id DESC',(mode,)):
            w.writerow([r['stamp'],r['name'],r['latency'],status(r['latency']),mode])
    return Response(out.getvalue(),mimetype='text/csv',headers={'Content-Disposition':'attachment; filename=network-history.csv'})
if __name__=='__main__': app.run(host='127.0.0.1',port=5000)
