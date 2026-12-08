"""Optional importer; run only if your data license permits publishing the snapshot."""
import os, json, urllib.request, datetime, pathlib
key=os.environ.get('FOOTBALL_DATA_TOKEN')
if not key: raise SystemExit('FOOTBALL_DATA_TOKEN is required')
if os.environ.get('ALLOW_PUBLIC_DATA')!='yes': raise SystemExit('Confirm redistribution rights first: ALLOW_PUBLIC_DATA=yes')
today=datetime.date.today(); start=today-datetime.timedelta(days=7); end=today+datetime.timedelta(days=7)
url=f'https://api.football-data.org/v4/matches?dateFrom={start}&dateTo={end}'
req=urllib.request.Request(url,headers={'X-Auth-Token':key})
with urllib.request.urlopen(req,timeout=30) as r: payload=json.load(r)
rows=[]
for m in payload.get('matches',[]):
    score=m.get('score',{}).get('fullTime',{}) if m['status']=='FINISHED' else {}
    rows.append(dict(id='fd-'+str(m['id']),league={'CL':'UCL','EL':'UEL'}.get(m['competition']['code'],m['competition']['code']),home=m['homeTeam'].get('name') or 'TBD',away=m['awayTeam'].get('name') or 'TBD',utc=m['utcDate'],status=m['status'],hs=score.get('home'),as_=score.get('away')))
    rows[-1]['as']=rows[-1].pop('as_')
path=pathlib.Path(__file__).resolve().parents[1]/'data/matches.json'
path.write_text(json.dumps({'source':'Football data provided by football-data.org','updatedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'matches':rows},ensure_ascii=False,indent=2),encoding='utf-8')
