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


ids=["UC7y_aajH8LnV1LVfr7d6ZtA","UCtsNIteCKjOH2BqXzhuXqMg","UCHhDMxu5xfyuKvxgzibzCwQ","UCIf_xEn5xgsmPcowZulegiQ","UCYyqYmUycIIlXd56pRzbt_Q","UCD6dJ-a4UrXm5eT2qINJLFQ","UCRFVZMCGXAR3_U5Vf2q3SVA","UCjs5q7pY736Uxf4xFLC9_0Q","UCrg64dR2Vlqoxefa5dBgUAw","UCpFYGeIcTK6PbRYLCoSf8IQ","UCN7k46yc0suAP2lchnvdHDg","UCIPqsAU0e6sx8W8qT9BXCQQ","UCg0wEBXS4RJ3Y_9zdvQ8C-w","UC0mq5_zrAtGyLA9ycDyfxZQ","UCLO9ERNZQvpPdLMIIGt1tBg","UCZymslGF-eqBwZNA7KDfxXA","UCdwPmDNIJTfXRI08DgrTMyQ"]
clips=[]
for c in batched(yt.channels,ids,'contentDetails'):
    r=yt.playlistItems().list(playlistId=c['contentDetails']['relatedPlaylists']['uploads'],part='contentDetails',maxResults=50).execute(num_retries=2)
    clips.extend(x['contentDetails']['videoId'] for x in r['items'])
samples=[]
for v in batched(yt.videos,clips,'snippet,statistics,contentDetails'):
    s=v['snippet']
    samples.append(dict(id=v['id'],channel=s['channelId'],name=s['channelTitle'],title=s['title'],date=s['publishedAt'],seconds=parse_iso_duration(v['contentDetails']['duration']),views=int(v['statistics'].get('viewCount',0))))
Path('siblings.json').write_text(json.dumps(samples,ensure_ascii=False))
import referrers
api=build('youtubeAnalytics','v2',credentials=build_credentials())
s=json.load(open('data/snapshots/2026-12-27.json'))
referrers.query.__globals__['__name__']='referrers'
extra=[]
for v in s['videos']:
    r=v['suggested_first_week']
    if len(r.get('sources',[]))>=23:
        try:
            for page in range(2,11):
                rows=api.reports().query(ids='channel==MINE',startDate=r['start'],endDate=r['end'],metrics='views,estimatedMinutesWatched',sort='-views',dimensions='insightTrafficSourceDetail',filters='video=='+v['video_id']+';insightTrafficSourceType==RELATED_VIDEO',maxResults=25,startIndex=(page-1)*25+1).execute().get('rows',[])
                if not rows:break
                new=[dict(video_id=k,views=n,minutes=m) for k,n,m in rows if len(k)==11 and k not in {x['video_id'] for x in r['sources']}]
                if not new:break
                r['sources'].extend(new)
                extra.extend(x['video_id'] for x in new)
        except Exception as e:print(type(e).__name__,getattr(e,'reason','')[:80])
s['suggested_catalog'].update(referrers.metadata(yt,extra))
for v in s['videos']:
    for x in v['suggested_first_week']['sources']:
        if x['video_id'] not in s['suggested_catalog']:x['video_id']=None
Path('verified.json').write_text(json.dumps(s,ensure_ascii=False))
