"""Sample upstream ids independently of clicks. Persist only public metadata."""
import datetime as dt
import hashlib
import json
import re
import unicodedata
from collections import defaultdict
from pathlib import Path

SOURCE_REPORT = "channel_traffic_source_a3"
SEED = "jfr-source-v1"
LIMITS = {"1":600, "2-5":400, "6+":500}
GENRES = [
    ("Jazz House", r"jazz[\s-]*house|house jazz|ジャズハウス|재즈\s*하우스"),
    ("House", r"\b(deep|tech|soulful|chill|funky|lounge|morning|afro|progressive|melodic) house\b|house (mix|music|set)|딥하우스"),
    ("Jazz", r"jazz|bossa nova|ジャズ|재즈|爵士"),
    ("Lo-fi", r"lo[ -]?fi\b|로파이|ローファイ"),
    ("Classical", r"classical|beethoven|mozart|chopin|vivaldi|tchaikovsky|古典|클래식"),
    ("Piano", r"piano|피아노|ピアノ|钢琴|鋼琴"),
    ("Ambient", r"ambient|ambience|asmr|soundscape|環境音"),
    ("Other music", r"music|playlist|official (video|mv)|lyrics|album|concert|songs|音楽|音乐|음악|guitar|vinyl|r&b|melodies|플레이리스트")
]
USES = [
    ("Focus",r"focus|study|work with me|deep work|for work|pomodoro|productivity|coding|勉強|集中|공부|집중|专注|学习"),
    ("Morning",r"morning|breakfast|brunch|早晨|清晨|아침|朝に|早起"),
    ("Cafe",r"cafe|coffee|카페|コーヒー|カフェ|咖啡"),
    ("Reading",r"read(ing)?\b|journal|読書|阅读|독서"),
    ("Rest",r"calm|cozy|sleep|relax|peaceful|healing|unwind|rest\b|睡眠|放松|힐링"),
    ("Night",r"night|evening|夜|저녁"),
    ("Movement",r"workout|stretch|yoga|posture|pilates|健身"),
    ("Travel",r"travel|walk(ing)? tour|driving|roadtrip|旅行|여행")
]
def classify(title):
    t = ''.join(c for c in unicodedata.normalize('NFKD',title or '').lower() if not unicodedata.combining(c))
    genres = [k for k,p in GENRES if re.search(p,t)]
    uses = [k for k,p in USES if re.search(p,t)]
    life = bool(re.search(r'vlog|morning routine|work with me|study with me|posture|workout|yoga|pilates|day in (my|the) life|architect.s own home|cafe hopping|브이로그|ルーティン',t))
    return dict(genre=genres[0] if genres else 'Unknown', contexts=uses,
                kind='Lifestyle' if life else 'Music' if genres else 'Unknown')

def sample(counts):
    groups=defaultdict(list)
    for k,n in counts.items():
        if n>0:
            groups["1" if n==1 else "2-5" if n<=5 else "6+"].append(k)
    out={}
    for name,ids in sorted(groups.items()):
        ids.sort(key=lambda k:hashlib.sha256((SEED+k).encode()).digest())
        cut=ids[:LIMITS[name]]
        for k in cut:
            out[k]={"stratum":name,"weight":len(ids)/len(cut)}
    return out

def batches(api, ids, part):
    for i in range(0,len(ids),50):
        yield from api.list(part=part,id=",".join(ids[i:i+50])).execute(num_retries=1).get("items",[])

def public_info(api, ids):
    out={}
    for item in batches(api.videos(), sorted(ids), "snippet,statistics,contentDetails,status"):
        if item.get('status',{}).get('privacyStatus')!='public':
            continue
        sn=item["snippet"]
        duration=item["contentDetails"].get("duration","")
        match=re.fullmatch(r'P(?:(\d+)D)?T(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?',duration)
        seconds=sum(int(n or 0)*u for n,u in zip(match.groups(),[86400,3600,60,1])) if match else None
        out[item["id"]]=dict(title=sn['title'],channel=sn['channelTitle'],channel_id=sn['channelId'],
            published=sn.get('publishedAt'),seconds=seconds,public_views=item.get("statistics",{}).get("viewCount"),
            **classify(sn['title']))
    subs={}
    for channel in batches(api.channels(),sorted({x["channel_id"] for x in out.values()}),"statistics"):
        stats=channel.get("statistics",{})
        if not stats.get("hiddenSubscriberCount"):
            subs[channel['id']]=stats.get('subscriberCount')
    for x in out.values():
        x['subscribers']=subs.get(x['channel_id'])
    return out

def update(api, creds, snap, folder):
    import reach
    from google.auth.transport.requests import AuthorizedSession
    # New watch-time data stays in Reporting API. Never write traffic details to Git.
    try:
        with AuthorizedSession(creds) as session:
            reach.job(session,SOURCE_REPORT)
    except Exception as exc:
        print("Source report setup:",type(exc).__name__)
    dates=snap.get("reach",{}).get("reports",{}).get("channel_reach_combined_a1",{}).get("dates",[])
    if not dates:
        return
    path=Path(folder)/'public_metadata'/'source_public.json'
    path.parent.mkdir(parents=True,exist_ok=True)
    now=dt.date.fromisoformat(snap['snapshot_date'])
    if path.exists():
        last=dt.date.fromisoformat(json.loads(path.read_text())['asof'])
        if now.isocalendar()[:2]==last.isocalendar()[:2] and last>=now-dt.timedelta(days=6):
            return
    counts=defaultdict(int)
    for v in snap['videos']:
        if v['privacy_status']!='public':
            continue
        for k,cell in v.get('reach_28d',{}).items():
            if k.startswith("video:"):
                counts[k[6:]]+=cell['impressions']
    if not counts:
        return
    selected=sample(counts)
    info=public_info(api, selected)
    if not info:
        return
    # No exposure, audience or click columns in this public-side cache.
    payload=dict(asof=str(now),seed=SEED,dates=dates,items=info)
    tmp=path.with_suffix('.tmp')
    tmp.write_text(json.dumps(payload,ensure_ascii=False,sort_keys=True))
    tmp.replace(path)
