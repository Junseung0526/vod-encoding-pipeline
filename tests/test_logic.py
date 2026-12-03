# API·검사·DLQ Lambda와 워커 로직 테스트 (배포 없이). template.yaml 안 코드를 꺼내 가짜 AWS(moto)로 실행한다.
# 실행: .venv/bin/python tests/test_logic.py  → all tests ok
import json, os, re, sys, tempfile, importlib.util
from moto import mock_aws
import boto3
TMP = tempfile.mkdtemp()
T = open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', 'template.yaml')).read()
SUBS = {'${MediaBucket}': 'media', '${AWS::Region}': 'us-east-1', '${AWS::StackName}': 'vod', '${JobQueue}': 'QURL',
        '${JobsTable}': 'jobs', '${WorkersTable}': 'workers', '${LogsTable}': 'logs'}
def dedent(body):
    ind = min(len(l) - len(l.lstrip(' ')) for l in body.split('\n') if l.strip())
    return '\n'.join(l[ind:] for l in body.split('\n'))
def lambda_src(name):  # Code.ZipFile 블록
    blk = T.split('\n  %s:' % name)[1].split('ZipFile: |\n')[1]
    body = re.match(r'((?: {10}.*\n|\n)+)', blk).group(1)
    src = dedent(body); assert len(src) < 4096, (name, len(src)); return src  # 인라인 코드 한도 4KB
def worker_src():
    src = dedent(T.split("cat > /opt/worker.py <<'EOF'\n")[1].split('\n            EOF')[0])
    for a, b in SUBS.items(): src = src.replace(a, b)
    assert '${' not in src, re.findall(r'\$\{[^}]+\}', src); return src
def load(name, src):
    p = os.path.join(TMP, name + '.py'); open(p, 'w').write(src)
    spec = importlib.util.spec_from_file_location(name, p); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
def body(r): return r['statusCode'], json.loads(r['body'])
def call(method, path, q=None): return body(api.handler({'requestContext': {'http': {'method': method}}, 'rawPath': path, 'queryStringParameters': q}, None))
os.environ.update(AWS_ACCESS_KEY_ID='x', AWS_SECRET_ACCESS_KEY='x', AWS_DEFAULT_REGION='us-east-1', AWS_REGION='us-east-1', WORKER_ID='w-1')
with mock_aws():
    s3, sqs, ddb = boto3.client('s3'), boto3.client('sqs'), boto3.client('dynamodb')
    s3.create_bucket(Bucket='media')
    for t in ('jobs', 'workers'): ddb.create_table(TableName=t, BillingMode='PAY_PER_REQUEST', AttributeDefinitions=[{'AttributeName': 'id', 'AttributeType': 'S'}], KeySchema=[{'AttributeName': 'id', 'KeyType': 'HASH'}])
    ddb.create_table(TableName='logs', BillingMode='PAY_PER_REQUEST', AttributeDefinitions=[{'AttributeName': 'pk', 'AttributeType': 'S'}, {'AttributeName': 'ts', 'AttributeType': 'S'}],
                     KeySchema=[{'AttributeName': 'pk', 'KeyType': 'HASH'}, {'AttributeName': 'ts', 'KeyType': 'RANGE'}])
    dlq = sqs.create_queue(QueueName='dlq')['QueueUrl']
    dlq_arn = sqs.get_queue_attributes(QueueUrl=dlq, AttributeNames=['QueueArn'])['Attributes']['QueueArn']
    q = sqs.create_queue(QueueName='q', Attributes={'VisibilityTimeout': '300', 'RedrivePolicy': json.dumps({'deadLetterTargetArn': dlq_arn, 'maxReceiveCount': 3})})['QueueUrl']
    os.environ.update(JOBS='jobs', WORKERS='workers', LOGS='logs', QUEUE=q, BUCKET='media', GROUP='vod-workers')
    api, val, dead = load('api', lambda_src('ApiFn')), load('val', lambda_src('ValidateFn')), load('dead', lambda_src('DeadLetterFn'))
    wk = load('worker', worker_src().replace("'QURL'", repr(q)))
    wk.protect = lambda on: None
    # API: 업로드 주소 발급 → UPLOADING
    assert call('GET', '/api/health') == (200, {'ok': True})
    assert call('GET', '/nope')[0] == 404
    s3.put_object(Bucket='media', Key='index.html', Body='<html>관리 화면</html>'.encode())
    r = api.handler({'requestContext': {'http': {'method': 'GET'}}, 'rawPath': '/'}, None)
    assert r['statusCode'] == 200 and r['headers']['Content-Type'].startswith('text/html') and '관리 화면' in r['body']
    code, d = call('POST', '/api/upload', {'name': 'a.mp4'}); job = d['job']
    import base64; assert code == 200 and 'video/' in base64.b64decode(d['post']['fields']['policy']).decode()
    assert call('GET', '/api/status')[1]['jobs'][0]['status'] == 'UPLOADING'
    s3ev = lambda j: {'Records': [{'s3': {'bucket': {'name': 'media'}, 'object': {'key': 'uploads/' + j, 'size': 10}}}]}
    # 검사 Lambda: 진짜 영상 → QUEUED + SQS 메시지
    s3.put_object(Bucket='media', Key='uploads/' + job, Body=b'\0\0\0\x18ftypisom' + b'\0' * 32)
    val.handler(s3ev(job), None)
    assert call('GET', '/api/status')[1]['waiting'] == 1
    # 가짜 영상 → FAILED + failed/ 기록, 대기열에는 안 들어감
    _, d2 = call('POST', '/api/upload', {'name': 'x.mp4'}); bad = d2['job']
    s3.put_object(Bucket='media', Key='uploads/' + bad, Body=b'hello this is text')
    val.handler(s3ev(bad), None)
    assert json.loads(s3.get_object(Bucket='media', Key='failed/%s.json' % bad)['Body'].read())['job'] == bad
    # 워커: 실패 2번은 재시도, 3번째 실패에서 FAILED + 메시지 삭제
    calls = []
    def boom(j): calls.append(j); raise RuntimeError('ffmpeg error')
    wk.encode = boom
    for n in (1, 2, 3):
        m = wk.receive(); assert m and m['Body'] == job and m['Attributes']['ApproximateReceiveCount'] == str(n), m
        wk.handle(m)
        if n < 3: sqs.change_message_visibility(QueueUrl=q, ReceiptHandle=m['ReceiptHandle'], VisibilityTimeout=0)  # 10초 기다리는 대신
    st = call('GET', '/api/status')[1]
    assert st['failed'] == 2 and len(calls) == 3 and sqs.receive_message(QueueUrl=q, WaitTimeSeconds=0).get('Messages') is None, st
    # 정상 인코딩 → DONE, 시도 횟수·워커 기록
    _, d3 = call('POST', '/api/upload', {'name': 'b.mp4'}); ok = d3['job']
    s3.put_object(Bucket='media', Key='uploads/' + ok, Body=b'\0\0\0\x18ftypisom' + b'\0' * 32); val.handler(s3ev(ok), None)
    wk.encode = lambda j: None
    m = wk.receive(); wk.handle(m)
    j = [x for x in call('GET', '/api/status')[1]['jobs'] if x['id'] == ok][0]
    assert j['status'] == 'DONE' and j['tries'] == 1 and j['worker'] == 'w-1', j
    # 같은 메시지가 또 와도 다시 인코딩하지 않음
    sqs.send_message(QueueUrl=q, MessageBody=ok); wk.encode = boom; calls.clear()
    wk.handle(wk.receive()); assert calls == []
    # DLQ Lambda: 워커가 3번 죽은 작업 → FAILED + failed/, 이미 끝난 작업은 그대로
    _, d4 = call('POST', '/api/upload', {'name': 'c.mp4'}); lost = d4['job']
    dead.handler({'Records': [{'body': lost}, {'body': ok}]}, None)
    js = {x['id']: x for x in call('GET', '/api/status')[1]['jobs']}
    assert js[lost]['status'] == 'FAILED' and 'DLQ' in js[lost]['error'] and js[ok]['status'] == 'DONE'
    s3.head_object(Bucket='media', Key='failed/%s.json' % lost)
    # 하트비트·로그가 상태 화면에 보임
    wk.WORKERS.put_item(Item={'id': 'w-1', 'cpu': '12.5', 'job': '-', 'seen': str(__import__('time').time()), 'ttl': 0})
    st = call('GET', '/api/status')[1]
    assert st['workers'][0]['state'] == 'running' and st['logs'] and len(st['logs']) <= 15, st
    # 워커 종료: 그룹이 없으면 409
    assert call('POST', '/api/kill')[0] == 409
    # 워커 종료: 실행 중인 인스턴스 하나를 Auto Scaling으로 종료 (대수는 유지 → 새로 띄움)
    ec2, asg = boto3.client('ec2'), boto3.client('autoscaling')
    lt = ec2.create_launch_template(LaunchTemplateName='wlt', LaunchTemplateData={'ImageId': 'ami-12345678', 'InstanceType': 't3.small'})
    asg.create_auto_scaling_group(AutoScalingGroupName='vod-workers', MinSize=1, MaxSize=4, DesiredCapacity=2, AvailabilityZones=['us-east-1a'],
                                  LaunchTemplate={'LaunchTemplateName': 'wlt', 'Version': '$Latest'})
    code, d = call('POST', '/api/kill'); assert code == 200 and d['terminating'].startswith('i-'), d
    assert asg.describe_auto_scaling_groups(AutoScalingGroupNames=['vod-workers'])['AutoScalingGroups'][0]['DesiredCapacity'] == 2
print('all tests ok')
