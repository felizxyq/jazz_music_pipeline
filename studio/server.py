import argparse, hashlib, json, mimetypes, re, sqlite3, subprocess
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from contextlib import closing
from taste import library

HERE = Path(__file__).resolve().parent
RID = '2026-12-12_nocturnal-urban-jazz-v1'
REL = HERE.parent / 'releases' / RID


def byte_range(value, size):
    if value is None:
        return 0, size - 1
    match = re.fullmatch(r'bytes=([0-9]*)-([0-9]*)', value, re.I)
    if not match or not size:
        raise ValueError
    a, b = match.groups()
    if not a:
        if not b or int(b) == 0:
            raise ValueError
        return max(0, size - int(b)), size - 1
    start, end = int(a), int(b) if b else size - 1
    if start >= size or end < start:
        raise ValueError
    return start, min(end, size - 1)


def catalog(root, rel=REL):
    cfg, man = [json.loads((rel / f).read_text()) for f in ('tracks.json', 'manifest.json')]
    if cfg['release_id'] != man['release_id'] or cfg['release_id'] != RID:
        raise ValueError('release mismatch')
    jobs = {t['track_no']: t for t in man['tracks'].values()}
    order = (rel / 'order.txt').read_text().splitlines()
    times = [s for s in (rel / 'timestamps.txt').read_text().splitlines() if s[:1].isdigit()]
    rows, paths = [], {}
    for t in cfg['tracks']:
        n, title = t['track_no'], t['title']
        job = jobs.get(n, {})
        name = order[n-1]
        if (Path(name).stem != f'{n:02} - {title}' or Path(name).name != name
                or times[n-1].split('  ')[1] != title or job.get('title', title) != title):
            raise ValueError(name)
        row = dict(n=n, title=title, time=times[n-1].split()[0], prompt=t.get('prompt'),
                   model=cfg['model'] if job else None, limits=cfg['guardrails'] if job else None,
                   source=t['source'], ref=cfg['ref_slice'] if n == 1 else None, ms=0)
        candidates = [root / 'releases' / RID / 'tracks' / name]
        if t.get('path'):
            candidates.append(root / t['path'])
        for p in candidates:
            if root not in p.resolve().parents or not p.is_file() or p.suffix not in ('.mp3', '.m4a'):
                continue
            try:
                duration = subprocess.check_output(['ffprobe','-v','error','-show_entries',
                    'format=duration','-of','csv=p=0',str(p)], timeout=8)
                row['ms'] = round(float(duration)*1000)
                row['hash'] = hashlib.sha256(p.read_bytes()).hexdigest()
                paths[n] = p
                break
            except (OSError, ValueError, subprocess.SubprocessError):
                row['ms'] = 0
        rows.append(row)
    return rows, paths


def record(db, rows, data):
    kind = data['kind']
    if kind == 'clip':
        row = next(r for r in rows if r['n'] == data['n'])
        a,b = data.get('a'),data.get('b')
        if not row['ms'] or not ((a is None and b is None) or
                (type(a) is type(b) is int and 0 <= a < b <= row['ms'])):
            raise ValueError
        data = dict(kind=kind,n=row['n'],a=a,b=b,sha=row['hash'],release=RID,
                    quote=data['quote'].strip(),uses=data['uses'],hypothesis=data.get('hypothesis',''))
        if not isinstance(data['uses'], list) or not data['quote']:
            raise ValueError
    else:
        parent = data['parent']
        clip = json.loads(db.execute('select body from events where id=?',(parent,)).fetchone()[0])
        if clip['kind'] != 'clip' or kind not in ('draft','withdraw'):
            raise ValueError
        data = dict(kind=kind,parent=parent,keep=data.get('keep','').strip(),change=data.get('change','').strip())
        if kind == 'draft' and not data['change']:
            raise ValueError
    return db.execute('insert into events(body) values(?)',(json.dumps(data,ensure_ascii=False),)).lastrowid


def history(db):
    return [dict(json.loads(body),id=i,utc=stamp) for i,body,stamp in db.execute('select * from events order by id')]


def export(events):
    lines = ['# Jazz For Real · Vol. 01', '当前问题：哪些听感值得带入新主题？']
    for e in events:
        lines.append(f"\n## #{e['id']} · {e['utc']} UTC")
        if e['kind']=='clip':
            span = '整曲' if e['a'] is None else f"{e['a']}–{e['b']} ms"
            lines.extend([f"{e['release']} / {e['n']} · {span} · {', '.join(e['uses'])}",
                          '原话：'+e['quote'], '待验证：'+e['hypothesis']])
        else:
            lines.append(f"来源 #{e['parent']} · "+('撤回判断' if e['kind']=='withdraw' else
                f"草稿 · 保留 {e['keep']} · 改变 {e['change']}"))
    return '\n'.join(lines+['\n下一步：复听来源片段，确认新草稿后再生成。'])


def preference(db, pair, choice=None):
    db.execute('create table if not exists comparisons(pair text, choice text, stamp text default current_timestamp)')
    if choice is not None:
        allowed = ('A','B','C','all','none') if pair.startswith('palm-01:') else ('A','B','both','neither')
        if choice not in allowed:
            raise ValueError
        db.execute('insert into comparisons(pair,choice) values (?,?)',(pair,choice))
    row = db.execute('select choice from comparisons where pair=? order by rowid desc limit 1',(pair,)).fetchone()
    return row[0] if row else None


class Handler(BaseHTTPRequestHandler):
    def reply(self, content, mime='application/json'):
        raw = content.encode()
        self.send_response(200)
        self.send_header('Content-Type', mime+'; charset=utf-8')
        self.send_header('Content-Length', str(len(raw)))
        self.send_header('Cache-Control','no-store')
        if self.path == '/CURRENT.md':
            self.send_header('Content-Disposition','attachment; filename="CURRENT.md"')
        self.end_headers()
        self.wfile.write(raw)

    def allowed(self):
        host = f'127.0.0.1:{self.server.server_port}'
        return self.headers.get('Host') == host and self.headers.get('Origin','http://'+host)=='http://'+host

    def do_GET(self):
        if not self.allowed():
            return self.send_error(403)
        if self.path in ('/palms','/palms/choice'):
            if not self.server.palms:
                return self.send_error(404)
            if self.path == '/palms':
                return self.reply((HERE/'compare.html').read_text(),'text/html')
            with closing(sqlite3.connect(self.server.db)) as db:
                return self.reply(json.dumps(preference(db,self.server.palms)))
        if self.path in ('/compare','/choice'):
            if not self.server.pair:
                return self.send_error(404)
            if self.path == '/compare':
                return self.reply((HERE/'compare.html').read_text(),'text/html')
            with closing(sqlite3.connect(self.server.db)) as db:
                return self.reply(json.dumps(preference(db,self.server.pair)))
        if self.path == '/taste':
            return self.reply((HERE/'taste.html').read_text(),'text/html')
        if self.path == '/library':
            return self.reply(json.dumps(dict(self.server.library,compare=bool(self.server.pair))))
        if self.path == '/':
            return self.reply((HERE/'index.html').read_text(),'text/html')
        if self.path in ('/state','/CURRENT.md'):
            with closing(sqlite3.connect(self.server.db)) as db:
                events = history(db)
            if self.path == '/CURRENT.md':
                return self.reply(export(events),'text/markdown')
            return self.reply(json.dumps(dict(rows=self.server.rows,events=events)))
        m = re.fullmatch('/audio/([0-9]+)',self.path)
        p = self.server.paths.get(int(m[1])) if m else None
        sample = re.fullmatch('/sample/([A-Z0-9]+)',self.path)
        if sample:
            p = self.server.samples.get(sample[1])
        if self.server.palms and self.path in ('/palms/A','/palms/B','/palms/C'):
            p = self.server.palm_dir / (self.path[-1]+'.mp3')
        if self.server.pair and self.path in ('/blind/A','/blind/B'):
            p = self.server.blind / (self.path[-1]+'.mp3')
        if not p or not p.is_file():
            return self.send_error(404)
        size = p.stat().st_size
        try:
            a,b = byte_range(self.headers.get('Range'),size)
        except ValueError:
            return self.send_error(416)
        self.send_response(206 if 'Range' in self.headers else 200)
        self.send_header('Content-Type',mimetypes.guess_type(str(p))[0] or 'audio/mp4')
        self.send_header('Accept-Ranges','bytes')
        if 'Range' in self.headers:
            self.send_header('Content-Range',f'bytes {a}-{b}/{size}')
        self.send_header('Content-Length',str(b-a+1))
        self.end_headers()
        with p.open('rb') as f:
            f.seek(a)
            try:
                self.wfile.write(f.read(b-a+1))
            except (BrokenPipeError, ConnectionResetError):
                pass

    def do_POST(self):
        if not self.allowed() or self.path not in ('/events','/choice','/palms/choice') or self.headers.get('Content-Type')!='application/json':
            return self.send_error(403)
        try:
            length=int(self.headers['Content-Length'])
            if not 0<length<=65536:
                raise ValueError
            with closing(sqlite3.connect(self.server.db)) as db, db:
                data=json.loads(self.rfile.read(length))
                if self.path in ('/choice','/palms/choice'):
                    pair=self.server.palms if self.path=='/palms/choice' else self.server.pair
                    if not pair or not data['choice']:
                        raise ValueError
                    i=preference(db,pair,data['choice'])
                else:
                    i=record(db,self.server.rows,data)
        except (ValueError,TypeError,AttributeError,KeyError,StopIteration,sqlite3.Error):
            return self.send_error(400)
        self.reply(json.dumps(i))


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--root',type=Path,default=HERE.parent)
    parser.add_argument('--port',type=int,default=8765)
    parser.add_argument('--data',type=Path,default=Path.home()/'Library/Application Support/JFR Studio')
    args=parser.parse_args()
    server=ThreadingHTTPServer(('127.0.0.1',args.port),Handler)
    server.rows,server.paths=catalog(args.root.resolve())
    server.library, server.samples = library(args.root.resolve())
    args.data.mkdir(mode=0o700,parents=True,exist_ok=True)
    server.blind=args.data/'pairs/p5-01/listen'
    server.pair=None
    if all((server.blind/f).is_file() for f in ('A.mp3','B.mp3','key.json')):
        server.pair='p5-01:'+hashlib.sha256((server.blind/'key.json').read_bytes()).hexdigest()
    server.palm_dir=args.data/'pairs/palm-01/listen'
    server.palms=None
    if all((server.palm_dir/f).is_file() for f in ('A.mp3','B.mp3','C.mp3','key.json')):
        server.palms='palm-01:'+hashlib.sha256((server.palm_dir/'key.json').read_bytes()).hexdigest()
    server.db=args.data/'taste.sqlite3'
    with closing(sqlite3.connect(server.db)) as db:
        db.execute('create table if not exists events(id integer primary key,body text,stamp text default current_timestamp)')
    print(len(server.paths),'playable',flush=True)
    server.serve_forever()
