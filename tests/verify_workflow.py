"""Verify HTTP behaviour. --local-db also checks PostgreSQL and removes only this run's local row."""
import argparse, json, re, uuid
from pathlib import Path
import requests

parser=argparse.ArgumentParser()
parser.add_argument('--base',default='http://localhost:8082')
parser.add_argument('--origin',default='http://localhost:5190')
parser.add_argument('--local-db',action='store_true')
args=parser.parse_args()
base=args.base.rstrip('/')
checks=[]
created=[]
con=None
before=None

def check(name,condition):
    if not condition:raise AssertionError(name)
    checks.append(name)

if args.local_db:
    import psycopg2
    cfg=dict(line.split('=',1) for line in Path('backend/src/main/resources/application.properties').read_text().splitlines() if '=' in line and not line.startswith('#'))
    con=psycopg2.connect(host='localhost',port=5433,dbname='urlshortener',user=cfg['spring.datasource.username'],password=cfg['spring.datasource.password'])
    with con.cursor() as cur:
        cur.execute('select id from public.urls');before={r[0] for r in cur.fetchall()}

try:
    health=requests.get(base+'/health',timeout=20)
    check('Health identifies URL Shortener',health.status_code==200 and health.json().get('application')=='url-shortener')
    original='https://example.com/url-shortener-verification?run='+uuid.uuid4().hex+'&source='+('local' if con else 'cloud')+'#result'
    response=requests.post(base+'/api/urls/shorten',json={'originalUrl':'  '+original+'  '},headers={'Origin':args.origin},timeout=20)
    check('Create returns 200 JSON',response.status_code==200 and 'application/json' in response.headers.get('content-type',''))
    link=response.json()['shortUrl'];code=link.rsplit('/',1)[-1];created.append((code,original))
    check('Six-character code on correct backend origin',bool(re.fullmatch('[a-zA-Z0-9]{6}',code)) and link.startswith(base+'/'))
    check('POST includes expected CORS header',response.headers.get('Access-Control-Allow-Origin')==args.origin)
    redirected=requests.get(link,allow_redirects=False,timeout=20)
    check('Link returns 302 Location',redirected.status_code==302 and redirected.headers.get('Location')==original)
    check('Redirect is not browser-cached',redirected.headers.get('Cache-Control')=='no-store')
    if con:
        with con.cursor() as cur:
            cur.execute('select original_url from public.urls where short_code=%s',(code,))
            check('New mapping is really saved in PostgreSQL',cur.fetchone()[0]==original)
            cur.execute('select short_code,original_url from public.urls where id=ANY(%s)',(list(before),))
            for oldcode,oldurl in cur.fetchall():
                old=requests.get(base+'/'+oldcode,allow_redirects=False,timeout=20)
                check('Existing local link still redirects',old.status_code==302 and old.headers.get('Location')==oldurl)
    for value in ['', 'example.com', 'http:/missing-host', 'ftp://example.com', 'javascript:alert(1)', 'https://user:pass@example.com', 'https://example.com:70000', 'https://example.com/'+'a'*2048]:
        bad=requests.post(base+'/api/urls/shorten',json={'originalUrl':value},timeout=20)
        check('Invalid input rejected '+str(len(checks)),bad.status_code==400 and isinstance(bad.json().get('message'),str))
    check('Missing field rejected',requests.post(base+'/api/urls/shorten',json={},timeout=20).status_code==400)
    check('Malformed JSON rejected',requests.post(base+'/api/urls/shorten',data='{broken',headers={'Content-Type':'application/json'},timeout=20).status_code==400)
    check('Malformed code returns 404',requests.get(base+'/invalid-code',timeout=20).status_code==404)
    check('Missing route returns 404',requests.get(base+'/api/missing/route',timeout=20).status_code==404)
    check('Wrong HTTP method returns 405',requests.get(base+'/api/urls/shorten',timeout=20).status_code==405)
    check('Wrong content type returns 415',requests.post(base+'/api/urls/shorten',data='hello',headers={'Content-Type':'text/plain'},timeout=20).status_code==415)
    preflight=requests.options(base+'/api/urls/shorten',headers={'Origin':args.origin,'Access-Control-Request-Method':'POST','Access-Control-Request-Headers':'content-type'},timeout=20)
    check('Allowed CORS preflight',preflight.status_code==200 and preflight.headers.get('Access-Control-Allow-Origin')==args.origin)
    denied=requests.options(base+'/api/urls/shorten',headers={'Origin':'https://unconfigured.example','Access-Control-Request-Method':'POST'},timeout=20)
    check('Unconfigured browser origin rejected',denied.status_code==403)
finally:
    if con:
        with con.cursor() as cur:
            for code,original in created:
                cur.execute('delete from public.urls where short_code=%s and original_url=%s',(code,original))
        con.commit()
        with con.cursor() as cur:
            cur.execute('select id from public.urls');after={r[0] for r in cur.fetchall()}
            check('Existing database records preserved; test row cleaned',before==after)
        con.close()

result={'base':base,'checks_passed':len(checks),'checks':checks,'synthetic_cloud_links':[base+'/'+c for c,_ in created] if not args.local_db else [],'local_fixture_cleaned':bool(args.local_db)}
out=Path('deployment-private');out.mkdir(exist_ok=True)
(out/('local-verification.json' if args.local_db else 'cloud-verification.json')).write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result,indent=2))
