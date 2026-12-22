from pathlib import Path
import urllib.request,json,concurrent.futures,datetime,hashlib
base=Path(__file__).resolve().parents[1]
repos=['MBradbourne/real-world-fake-data','Workout-Wednesday/data']
def get(u):
 return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'first-look2-research'}),timeout=90).read()
refs={}
for repo in repos:
 info=json.loads(get('https://api.github.com/repos/'+repo)); branch=info['default_branch']; commit=json.loads(get('https://api.github.com/repos/'+repo+'/commits/'+branch))['sha'];refs[repo]=commit
 (base/'provenance'/(repo.replace('/','__')+'_repository.json')).write_text(json.dumps({'repository':repo,'commit':commit,'default_branch':branch,'license':info.get('license'),'description':info['description'],'retrieved_at':datetime.datetime.now(datetime.timezone.utc).isoformat()},indent=2))
 (base/'provenance'/(repo.replace('/','__')+'_README.md')).write_bytes(get('https://raw.githubusercontent.com/'+repo+'/'+commit+'/README.md'))
selection=[
('rwfd_call_center',repos[0],'Call Center.csv'),
('rwfd_hospital_er',repos[0],'Hospital ER.csv'),
('rwfd_human_resources',repos[0],'Human Resources.csv'),
('rwfd_financials',repos[0],'Financials.csv'),
('rwfd_social_media',repos[0],'SocialMedia.csv'),
('rwfd_supply_chain',repos[0],'Supply Chain.xlsx'),
('wow_stocks',repos[1],'2022/Stocks.csv'),
('wow_mortgage_rates',repos[1],'2023/Mortgage Rates.xlsx'),
('wow_bike_sharing',repos[1],'2025/dc_bikeshare.xlsx'),
('wow_denver_weather',repos[1],'2024/DENWeatherData.xlsx'),
('tableau_superstore',repos[1],'2021/Sample - Superstore.xls')]
def fetch(item):
 id,repo,path=item;url='https://raw.githubusercontent.com/'+repo+'/'+refs[repo]+'/'+urllib.parse.quote(path);b=get(url);dest=base/'raw'/(id+Path(path).suffix.lower());dest.write_bytes(b)
 return {'id':id,'publisher_repository':repo,'repository_commit':refs[repo],'source_path':path,'source_url':url,'source_page':'https://github.com/'+repo+'/blob/'+refs[repo]+'/'+urllib.parse.quote(path),'retrieved_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'raw_file':str(dest.relative_to(base.parent.parent)),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'licence':{'status':'unspecified','note':'No repository licence reported by GitHub and no data licence found in repository README. Public availability is not an open-licence grant.'}}
results=[]
with concurrent.futures.ThreadPoolExecutor(max_workers=5) as ex:
 for r in ex.map(fetch,selection): results.append(r);print(r['id'],r['bytes'])
(base/'manifest.json').write_text(json.dumps({'purpose':'Initial analyst dataset corpus; sources downloaded, not an empirical generalisability result','datasets':results},indent=2))
