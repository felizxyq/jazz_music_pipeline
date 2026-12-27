from fetch_youtube import build, build_credentials, parse_iso_duration
import datetime as dt
import json
from pathlib import Path

yt = build('youtube','v3',credentials=build_credentials())
now=dt.datetime.now(dt.timezone.utc)
since=(now-dt.timedelta(days=30)).strftime('%Y-%m-%dT%H:%M:%SZ')
def batched(resource, ids, parts):
    ids=sorted(set(ids))
    for i in range(0,len(ids),50):
        yield from resource().list(id=','.join(ids[i:i+50]),part=parts,maxResults=50).execute(num_retries=2)['items']

queries=['bright morning jazz playlist','morning bossa nova cafe guitar','jazz hop feel good groove playlist','재즈 그루브 플레이리스트','재즈 아침 카페 플레이리스트','朝 ジャズ カフェ BGM','relaxing evening soft jazz guitar','rainy jazz reading cozy','cinematic jazz noir city night playlist','watercolor jazz playlist','水彩 ジャズ BGM','jazz therapy relaxing instrumental']
found={}
errors=[]
for q in queries:
    for order in ['relevance','date','viewCount']:
        try:
            r=yt.search().list(part='id',q=q,type='video',videoDuration='long',order=order,
                publishedAfter=since,maxResults=50).execute(num_retries=1)
            for v in r.get('items',[]):
                found.setdefault(v['id']['videoId'],[]).append([q,order])
        except Exception as e:
            errors.append([q,order,type(e).__name__,getattr(getattr(e,'resp',None),'status',0)])
videos=[]
for v in batched(yt.videos,found,'snippet,statistics,contentDetails'):
    s=v['snippet']
    dur=parse_iso_duration(v['contentDetails']['duration'])
    if dur>1200 and s['liveBroadcastContent']=='none' and s['publishedAt']>=since:
        videos.append(dict(id=v['id'],channel=s['channelId'],name=s['channelTitle'],title=s['title'],
                      date=s['publishedAt'],seconds=dur,views=int(v['statistics'].get('viewCount',0)),queries=found[v['id']]))
channels={}
for c in batched(yt.channels,[v['channel'] for v in videos],'statistics,contentDetails'):
    count=int(c['statistics']['videoCount'])
    row=channels[c['id']]=dict(count=count,subs=c['statistics'].get('subscriberCount'))
    if 1<=count<=15:
        try:
            r=yt.playlistItems().list(playlistId=c['contentDetails']['relatedPlaylists']['uploads'],part='contentDetails',maxResults=50).execute(num_retries=1)
            dates=[x['contentDetails']['videoPublishedAt'] for x in r['items'] if 'videoPublishedAt' in x['contentDetails']]
            if dates and 'nextPageToken' not in r:
                row.update(first=min(dates),listed=len(dates))
        except Exception:
            continue
print('Market sample:',len(videos),len(channels),len(errors),errors[:1])
Path('market.json').write_text(json.dumps(dict(at=now.isoformat(),queries=queries,errors=errors,videos=videos,channels=channels),ensure_ascii=False))
