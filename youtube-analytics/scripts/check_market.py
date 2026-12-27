from fetch_youtube import build_credentials, build
import referrers,json
from pathlib import Path
cred=build_credentials()
a=build('youtubeAnalytics','v2',credentials=cred)
y=build('youtube','v3',credentials=cred)
p=Path('data/snapshots/2026-12-26.json')
s=json.loads(p.read_text())
options=[(25,'views,estimatedMinutesWatched'),(10,'views,estimatedMinutesWatched'),(10,'views')]
out={}
for vid in ['AnSKDnk1IsU','RojD82N33ak']+[v['video_id'] for v in s['videos'] if v['video_id'] not in ['AnSKDnk1IsU','RojD82N33ak']]+[None]:
    for limit,m in options:
        try:
            filters='insightTrafficSourceType==RELATED_VIDEO'+(';video=='+vid if vid else '')
            r=a.reports().query(ids='channel==MINE',dimensions='insightTrafficSourceDetail',filters=filters,metrics=m,sort='-views',maxResults=limit,startDate='2026-12-11',endDate='2026-12-26').execute()
            rows=r.get('rows',[])
            print(vid,limit,m,len(rows))
            out[vid or 'all']=rows
            break
        except Exception as e:
            print(vid,limit,m,type(e).__name__,getattr(e,'reason','')[:100])
    if vid=='AnSKDnk1IsU' and vid not in out:
        options=options[:1]
ids={x[0] for r in out.values() for x in r if len(x[0])==11}
catalog=referrers.metadata(y,ids)
Path('source.json').write_text(json.dumps(dict(rows={k:[x for x in v if x[0] in catalog] for k,v in out.items()},catalog=catalog),ensure_ascii=False))
