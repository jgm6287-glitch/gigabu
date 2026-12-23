# 위키백과의 고속도로 문서에서 톨게이트 이름만 뽑아 roads/tg.txt로 저장한다. 요청은 한 달에 몇 번뿐이다
import datetime,json,re,sys,time,urllib.parse,urllib.request
API='https://ko.wikipedia.org/w/api.php';LIST='대한민국의 고속도로 영업소 목록';NAME=re.compile(r'^[가-힣A-Za-z0-9·]{1,20}$')
def get(titles):
    d=urllib.parse.urlencode({'action':'query','prop':'revisions','rvslots':'main','rvprop':'content','format':'json','formatversion':'2','redirects':'1','maxlag':'5','titles':'|'.join(titles)}).encode()
    r=urllib.request.Request(API,d,{'User-Agent':'gigabu-roads/1.0 (https://github.com/jgm6287-glitch/gigabu)'})
    j=json.load(urllib.request.urlopen(r,timeout=60));return {p['title']:p['revisions'][0]['slots']['main']['content'] for p in j['query']['pages'] if p.get('revisions')}
T=get(['틀:대한민국의 고속도로',LIST]);out={}
def add(n,road):
    n=re.sub(r'\(.*?\)','',n).replace(' ','');road=re.sub(r'\s*\(.*\)$','',road).strip()
    if NAME.match(n) and re.match(r'^[가-힣0-9]{2,20}$',road):out.setdefault(n,road)
road=''
for row in T[LIST].split('|-'):
    m=re.search(r'\[\[([^\]|]*고속도로[^\]|]*)(?:\|[^\]]*)?\]\]\s*\|\|',row)
    if m:road=m[1]
    m=re.search(r'([가-힣A-Za-z0-9·()]+?)(?:하이패스)?영[업엄]소\s*\|\|',row)
    if m and road:add(m[1],road)
a=len(out);links=sorted({m.split('#')[0].strip() for t in T.values() for m in re.findall(r'\[\[([^\]|]+)',t)});roads=[l for l in links if re.search(r'고속도로(제?\d*지선)?( \(.*\))?$',l) and '기업' not in l and ':' not in l and '대한민국' not in l]
for i in range(0,len(roads),40):
    time.sleep(3)
    for title,text in get(roads[i:i+40]).items():
        for row in re.split(r'\n\|-',text):
            if '||' not in row or re.search(r'미개통|예정|공사|계획|폐쇄|폐지',row):continue
            m=re.search(r'\[\[([가-힣0-9·]+) (?:하이패스 )?나들목',row)
            if m:add(m[1],title)
print('영업소',a,'전체',len(out),'고속도로',len(roads))
if a<300:sys.exit('목록이 이상해서 저장하지 않습니다')
open('roads/tg.txt','w').write('#'+datetime.date.today().isoformat()+'\n'+'\n'.join(f'{n}|{r}' for n,r in sorted(out.items()))+'\n')
