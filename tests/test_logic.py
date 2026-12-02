import re, sys, os, json, threading, importlib.util
from datetime import datetime
from moto import mock_aws
import boto3, pymysql
import tempfile
TMP = tempfile.mkdtemp()
T = open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "template.yaml")).read()
def extract(name):
    body = re.search(r"cat > /opt/%s <<'EOF'\n(.*?)\n\s*EOF\n" % name, T, re.S).group(1)
    ind = len(body) - len(body.lstrip(' '))
    src = '\n'.join(l[ind:] for l in body.split('\n'))
    for a, b in {'${MediaBucket}': 'media', '${AWS::Region}': 'us-east-1', '${Db.Endpoint.Address}': '127.0.0.1', '${DbPassword}': 'testpass1'}.items():
        src = src.replace(a, b)
    assert '${' not in src, re.findall(r'\$\{[^}]+\}', src)
    p = os.path.join(TMP, name); open(p, "w").write(src); return p
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
os.environ.update(AWS_ACCESS_KEY_ID='x', AWS_SECRET_ACCESS_KEY='x', AWS_DEFAULT_REGION='us-east-1', WORKER_ID='w-1')
with mock_aws():
    s3 = boto3.client('s3', region_name='us-east-1'); s3.create_bucket(Bucket='media')
    api = load('api', extract('api.py')); api.DB['port'] = 13306
    wk = load('worker', extract('worker.py')); wk.DB['port'] = 13306
    for t in ('jobs', 'workers', 'logs'): 
        try: api.sql('DROP TABLE ' + t)
        except Exception: pass
    for q in api.SCHEMA: api.sql(q)
    # API
    code, d = api.upload({'name': ['a.mp4']}); assert code == 200 and api.JOB_RE.match(d['job']), d
    job = d['job']; import base64; assert 'video/' in base64.b64decode(d['post']['fields']['policy']).decode()
    assert api.uploaded({'job': ['../x']})[0] == 400
    assert api.uploaded({'job': [job]})[0] == 409  # 아직 S3에 없음
    s3.put_object(Bucket='media', Key='uploads/' + job, Body=b'\0\0\0\x18ftypisom')
    assert api.uploaded({'job': [job]})[0] == 200
    assert api.uploaded({'job': [job]})[0] == 409  # 중복 등록 방지
    # 워커 선점
    j = wk.claim(); assert j['id'] == job and j['tries'] == 1, j
    assert wk.claim() is None
    api.sql("UPDATE jobs SET lease_until = UTC_TIMESTAMP() - INTERVAL 1 SECOND WHERE id = %s", (job,))
    wk.ID = 'w-2'; j = wk.claim(); assert j['tries'] == 2 and api.sql('SELECT worker FROM jobs', one=True)['worker'] == 'w-2'
    api.sql("UPDATE jobs SET lease_until = UTC_TIMESTAMP() - INTERVAL 1 SECOND, tries = 3 WHERE id = %s", (job,))
    assert wk.claim() is None  # 3회 제한
    # 최종 실패 → failed/ 기록
    wk.fail(job, '영상 파일이 아님', True)
    assert api.sql('SELECT status FROM jobs', one=True)['status'] == 'FAILED'
    assert json.loads(s3.get_object(Bucket='media', Key='failed/%s.json' % job)['Body'].read())['job'] == job
    # 동시 선점: 20건을 5개 스레드가 → 중복 없음
    for i in range(20): api.sql("INSERT INTO jobs (id, name, status, created) VALUES (%s, 'x', 'QUEUED', UTC_TIMESTAMP())", ('20260101T0000%02d-abcdef' % i,))
    got, lock = [], threading.Lock()
    def run():
        while True:
            r = wk.claim()
            if not r: return
            with lock: got.append(r['id'])
    ts = [threading.Thread(target=run) for _ in range(5)]; [t.start() for t in ts]; [t.join() for t in ts]
    assert len(got) == 20 and len(set(got)) == 20, (len(got), len(set(got)))
    # 하트비트 + 종료 요청
    api.sql("INSERT INTO workers (id, cpu, seen) VALUES ('w-9', 12.5, UTC_TIMESTAMP())")
    code, d = api.kill({}); assert code == 200 and d['terminating'] == 'w-9'
    assert api.kill({})[0] == 409
    wk.log('테스트 로그')
    code, d = api.status({}); assert code == 200 and d['encoding'] == 20 and d['failed'] == 1 and d['logs'][0]['msg'] == '테스트 로그', d
    json.dumps(d, default=api.enc)
    # HTTP 경로
    from http.server import ThreadingHTTPServer; import urllib.request
    srv = ThreadingHTTPServer(('127.0.0.1', 0), api.H); threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = 'http://127.0.0.1:%d' % srv.server_address[1]
    assert json.loads(urllib.request.urlopen(base + '/api/health').read()) == {'ok': True}
    assert 'workers' in json.loads(urllib.request.urlopen(base + '/api/status').read())
    srv.shutdown()
print('all tests ok')
