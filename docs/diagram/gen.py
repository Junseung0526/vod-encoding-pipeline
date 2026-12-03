from xml.sax.saxutils import escape
cells=[]; n=[1]
def nid(): n[0]+=1; return 'c%d'%n[0]
ICON='sketch=0;outlineConnect=0;fontColor=#232F3E;gradientColor=none;strokeColor=#ffffff;dashed=0;verticalLabelPosition=bottom;verticalAlign=top;align=center;html=1;fontSize=12;fontStyle=0;aspect=fixed;shape=mxgraph.aws4.resourceIcon;'
COL={'net':'#8C4FFF','cmp':'#ED7100','sto':'#7AA116','db':'#C925D1','int':'#E7157B','mgt':'#E7157B','sec':'#DD344C'}
def icon(x,y,res,cat,label,s=64):
    i=nid(); cells.append(f'<mxCell id="{i}" value="{escape(label)}" style="{ICON}resIcon=mxgraph.aws4.{res};fillColor={COL[cat]};" vertex="1" parent="1"><mxGeometry x="{x}" y="{y}" width="{s}" height="{s}" as="geometry"/></mxCell>'); return i
def shape(x,y,w,h,style,label):
    i=nid(); cells.append(f'<mxCell id="{i}" value="{escape(label)}" style="{style}" vertex="1" parent="1"><mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>'); return i
def group(x,y,w,h,gr,color,label,fill='none',dashed=0,center=False):
    st=(f'points=[];outlineConnect=0;gradientColor=none;html=1;whiteSpace=wrap;fontSize=13;fontStyle=1;container=0;pointerEvents=0;collapsible=0;recursiveResize=0;'
        f'shape=mxgraph.aws4.{"groupCenter" if center else "group"};grIcon=mxgraph.aws4.{gr};grStroke=1;strokeColor={color};fillColor={fill};verticalAlign=top;'
        f'align={"center" if center else "left"};spacingLeft={0 if center else 30};spacingTop={25 if center else 0};fontColor={color};dashed={dashed};')
    return shape(x,y,w,h,st,label)
E='edgeStyle=orthogonalEdgeStyle;rounded=1;html=1;endArrow=block;endFill=1;strokeColor=#545B64;strokeWidth=1.5;fontSize=11;fontColor=#232F3E;labelBackgroundColor=#ffffff;'
def edge(a,b,label='',extra='',pts=(),lx=None):
    i=nid(); wp=''.join(f'<mxPoint x="{x}" y="{y}"/>' for x,y in pts)
    g=f'<mxGeometry {"x=\"%s\" "%lx if lx is not None else ""}relative="1" as="geometry">{"<Array as=\"points\">"+wp+"</Array>" if wp else ""}</mxGeometry>'
    cells.append(f'<mxCell id="{i}" value="{escape(label)}" style="{E}{extra}" edge="1" parent="1" source="{a}" target="{b}">{g}</mxCell>')
TXT='text;html=1;align=left;verticalAlign=top;whiteSpace=wrap;fontSize=11;fontColor=#545B64;'

shape(170,0,900,36,'text;html=1;fontSize=20;fontStyle=1;align=left;verticalAlign=middle;fontColor=#232F3E;','VOD Encoding Pipeline · AWS 아키텍처 (서비스 15개)')
user=shape(40,430,64,64,'sketch=0;outlineConnect=0;fontColor=#232F3E;fillColor=#232F3E;strokeColor=none;dashed=0;verticalLabelPosition=bottom;verticalAlign=top;align=center;html=1;fontSize=12;aspect=fixed;shape=mxgraph.aws4.users;','사용자<br>(브라우저)')
mail=shape(40,850,64,64,'sketch=0;outlineConnect=0;fontColor=#232F3E;fillColor=#232F3E;strokeColor=none;dashed=0;verticalLabelPosition=bottom;verticalAlign=top;align=center;html=1;fontSize=12;aspect=fixed;shape=mxgraph.aws4.email_2;','관리자<br>이메일')
group(160,50,1520,960,'group_aws_cloud_alt','#232F3E','AWS Cloud')
group(370,100,1290,880,'group_region','#00A4A6','Region us-east-1 (AWS Academy Learner Lab)',dashed=1)
apigw=icon(440,190,'api_gateway','int','API Gateway<br>HTTP API (HTTPS)<br>화면 + /api/*')
apifn=icon(650,190,'lambda','cmp','Lambda<br>화면 · API (업로드 주소 ·<br>상태 · 워커 종료)')
ddb=icon(880,190,'dynamodb','db','DynamoDB<br>작업 상태 · 워커 · 로그')
group(400,340,640,360,'group_vpc2','#8C4FFF','VPC 10.0.0.0/16 · 퍼블릭 서브넷 2개 (AZ 2곳)')
wg=group(430,400,580,190,'group_auto_scaling_group','#D86613','Auto Scaling 그룹 · 인코딩 워커 (t3.small 1~4대, ffmpeg·HLS)',dashed=1,center=True)
w=[icon(475+i*130,465,'ec2','cmp','워커',48) for i in range(4)]
vpc=icon(965,620,'vpc','net','VPC',48)
shape(440,605,500,80,TXT,'보안 그룹: 워커는 들어오는 연결 없음 (나가는 것만)<br>IAM: 미리 만들어진 LabRole · LabInstanceProfile 사용<br>바쁜 워커는 축소 대상에서 보호 (scale-in protection)')
sqs=icon(1120,430,'sqs','int','SQS 작업 대기열<br>5분 숨김 · 3번까지')
dlq=icon(1120,640,'sqs','int','SQS DLQ<br>(3번 실패한 작업)')
dlqfn=icon(1120,800,'lambda','cmp','Lambda<br>DLQ → 실패 처리',48)
s3=icon(1290,250,'s3','sto','S3 미디어 버킷<br>outputs/만 공개<br>uploads/ 비공개')
gl=icon(1520,250,'glacier','sto','S3 Glacier<br>원본 1일 후 이동')
lam=icon(1290,430,'lambda','cmp','Lambda<br>업로드 검사<br>(매직 바이트)')
cw=icon(440,820,'cloudwatch_2','mgt','CloudWatch<br>지표 · 알람 · 대시보드')
sns=icon(640,820,'sns','int','SNS<br>알림 토픽')
cfn=icon(820,820,'cloudformation','mgt','CloudFormation<br>template.yaml 1개')
iam=icon(1290,640,'identity_and_access_management','sec','IAM<br>LabRole',48)
ssm=icon(960,820,'systems_manager','mgt','Systems Manager<br>최신 AMI 조회',48)
ct=icon(1290,820,'cloudtrail','mgt','CloudTrail<br>감사 로그 → S3',48)

shape(1450,420,200,330,TXT+'fontSize=12;fillColor=#F7F7F7;strokeColor=#D5DBDB;spacing=8;','<b>흐름</b><br>① 사용자 → API Gateway (HTTPS)<br>② 브라우저 → S3 직접 업로드<br>③ S3 이벤트 → Lambda 검사<br>④ 진짜 영상만 SQS에 등록<br>⑤ 워커가 SQS에서 꺼내 변환<br>　720/480/360p + HLS → S3<br>⑥ S3 outputs/에서 HLS 재생<br>　(화질 자동 전환)<br><br><b>장애</b>: 워커가 죽으면 5분 뒤 메시지가 다시 보임 → 다른 워커가 처리, 3번 실패 → DLQ<br><b>자동 확장</b>: 워커당 대기 작업 수 → Auto Scaling<br><b>알림</b>: S3 이벤트 · 알람 · ASG → SNS → 메일')
edge(user,apigw,'① 접속 (HTTPS)',pts=((72,222),))
edge(s3,user,'⑥ HLS 재생 (outputs/ 공개 읽기)',extra='exitX=0.25;exitY=0;',pts=((1306,140),(100,140),(100,430)),lx=-0.3)
edge(apifn,s3,'화면(index.html)',extra='dashed=1;exitX=1;exitY=0.25;',pts=((800,160),(1290,160),(1290,282)),lx=0.4)
edge(user,s3,'② 서명 URL로 S3에 직접 업로드 (100MB, video/*)',extra='dashed=1;strokeColor=#7AA116;fontColor=#3F6D0B;',pts=((72,80),(1340,80)))
edge(apigw,apifn,'')
edge(apifn,ddb,'')
edge(s3,lam,'③ 업로드 이벤트')
edge(lam,sqs,'④ 통과 → 등록')
edge(sqs,wg,'⑤ 작업 꺼내기',extra='exitX=0;exitY=0.5;entryX=1;entryY=0.5;')
edge(wg,s3,'원본 받기 · 결과 올리기',extra='startArrow=block;startFill=1;exitX=0.85;exitY=0;',pts=((923,370),(1250,370),(1250,282)),lx=0.3)
edge(sqs,dlq,'3번 실패')
edge(dlq,dlqfn,'')
edge(s3,gl,'수명 주기')
edge(wg,cw,'대기 작업 수 ⇄ 자동 확장 (워커당 2개)',extra='startArrow=block;startFill=1;strokeColor=#D86613;fontColor=#D86613;exitX=0;exitY=0.8;',pts=((412,552),(412,760),(472,760)),lx=0.6)
edge(cw,sns,'알람 (워커 4대 · DLQ)')
edge(s3,sns,'완료 · 실패 이벤트',extra='dashed=1;exitX=1;exitY=0.85;',pts=((1420,304),(1420,790),(672,790)),lx=0.55)
edge(sns,mail,'메일',pts=((672,960),(72,960)))
xml='<mxfile host="app.diagrams.net"><diagram id="vod" name="Architecture"><mxGraphModel dx="1700" dy="1050" grid="1" gridSize="10" guides="1" page="1" pageWidth="1700" pageHeight="1050" math="0" shadow="0"><root><mxCell id="0"/><mxCell id="1" parent="0"/>'+''.join(cells)+'</root></mxGraphModel></diagram></mxfile>'
# 결과: 같은 폴더의 architecture.drawio를 덮어쓰고, PNG 렌더링용 뷰어 URL을 출력한다
import os,zlib,base64,urllib.parse
here=os.path.dirname(os.path.abspath(__file__))
open(os.path.join(here,'architecture.drawio'),'w').write(xml)
d=zlib.compressobj(9,zlib.DEFLATED,-15); comp=d.compress(urllib.parse.quote(xml,safe="~()*!.'-_").encode())+d.flush()
print('https://viewer.diagrams.net/?highlight=0000ff&nav=0&toolbar=&border=20#R'+urllib.parse.quote(base64.b64encode(comp).decode(),safe=''))
