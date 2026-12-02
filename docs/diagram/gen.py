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
cf=icon(220,430,'cloudfront','net','CloudFront<br>HTTPS · OAC<br>/api/* → ALB')
group(370,100,1290,880,'group_region','#00A4A6','Region us-east-1 (AWS Academy 샌드박스)',dashed=1)
group(400,160,780,580,'group_vpc2','#8C4FFF','VPC 10.0.0.0/16 · 퍼블릭 서브넷 2개 (AZ 2곳)')
alb=icon(440,250,'elastic_load_balancing','net','Application<br>Load Balancer<br>헬스체크 /api/health')
group(580,190,300,170,'group_auto_scaling_group','#D86613','Auto Scaling 그룹 · API (t3.micro 1~2대)',dashed=1,center=True)
a1=icon(640,250,'ec2','cmp','API 서버',48); a2=icon(770,250,'ec2','cmp','API 서버',48)
wg=group(580,450,440,190,'group_auto_scaling_group','#D86613','Auto Scaling 그룹 · 인코딩 워커 (t3.small 1~4대, ffmpeg·HLS)',dashed=1,center=True)
w=[icon(610+i*105,515,'ec2','cmp','워커',48) for i in range(4)]
db=icon(1060,290,'rds','db','RDS MySQL<br>작업 대기열<br>(SKIP LOCKED, 5분 임대)')
vpc=icon(1105,655,'vpc','net','VPC',48)
shape(490,650,520,80,TXT,'보안 그룹: 인터넷 → ALB:80 / ALB → API:80<br>API·워커 → DB:3306 / 워커는 인바운드 없음<br>DB는 인터넷 비공개 (PubliclyAccessible=false)')
s3=icon(1290,300,'s3','sto','S3 미디어 버킷<br>uploads/ · meta/<br>outputs/ · failed/')
gl=icon(1520,300,'glacier','sto','S3 Glacier<br>원본 1일 후 이동')
lam=icon(1290,520,'lambda','cmp','Lambda<br>업로드 검증<br>(매직 바이트)')
cw=icon(440,820,'cloudwatch_2','mgt','CloudWatch<br>지표 · 알람 · 대시보드')
sns=icon(660,820,'sns','int','SNS<br>알림 토픽')
cfn=icon(900,820,'cloudformation','mgt','CloudFormation<br>template.yaml 1개')
iam=icon(1080,820,'identity_and_access_management','sec','IAM<br>기존 역할 사용')
ssm=icon(1260,820,'systems_manager','mgt','Systems Manager<br>최신 AMI 조회')
ct=icon(1440,820,'cloudtrail','mgt','CloudTrail<br>감사 로그 → S3')

shape(1450,440,200,250,TXT+'fontSize=12;fillColor=#F7F7F7;strokeColor=#D5DBDB;spacing=8;','<b>흐름</b><br>① 사용자 → CloudFront<br>② 브라우저 → S3 직접 업로드<br>③ 워커가 RDS 대기열에서 작업 선점<br>④ S3 이벤트 → Lambda 검증<br>⑤ 워커 ffmpeg 변환<br>　720/480/360p + HLS → S3<br>⑥ CloudFront로 HLS 재생<br>　(화질 자동 전환)<br><br><b>자동 확장</b>: CPU → CloudWatch → Auto Scaling<br><b>알림</b>: S3 이벤트 · 알람 · ASG → SNS → 메일')
edge(user,cf,'① 접속 (HTTPS)')
edge(cf,alb,'/api/*')
edge(cf,s3,'화면 · HLS 재생 ⑥',extra='dashed=0;',pts=((252,140),(1322,140)))
edge(user,s3,'② 서명 URL로 S3에 직접 업로드 (100MB, video/*)',extra='dashed=1;strokeColor=#7AA116;fontColor=#3F6D0B;',pts=((72,80),(1340,80)))
edge(alb,a1,'')
edge(a2,db,'작업 등록 (QUEUED)',extra='entryX=0.5;entryY=0;',pts=((1092,274),))
edge(w[3],db,'③ 작업 선점 (SKIP LOCKED)',extra='exitX=1;exitY=0.25;entryX=0;entryY=0.5;',pts=((1000,527),(1000,322)))
edge(s3,lam,'④ 업로드 이벤트<br>⇄ meta/ 검증 결과',extra='startArrow=block;startFill=1;exitX=1;exitY=0.6;entryX=0.75;entryY=0;',pts=((1385,338),(1385,495),(1338,495)))
edge(w[3],s3,'⑤ 원본 받기 · 결과 올리기',extra='startArrow=block;startFill=1;exitX=1;exitY=0.75;',pts=((1250,551),(1250,350)))
edge(s3,gl,'수명 주기')
edge(wg,cw,'CPU 지표 ⇄ 자동 확장 (목표 50%)',extra='startArrow=block;startFill=1;strokeColor=#D86613;fontColor=#D86613;exitX=0;exitY=0.8;',pts=((472,602),),lx=0.7)
edge(cw,sns,'알람 (워커 4대 · API 장애)')
edge(s3,sns,'완료(thumb.jpg) · 실패(failed/) 이벤트',extra='dashed=1;exitX=1;exitY=0.85;',pts=((1420,354),(1420,795),(692,795)),lx=0.6)
edge(sns,mail,'메일',pts=((692,960),(72,960)))
edge(cfn,iam,'',extra='endArrow=none;dashed=1;')
edge(ssm,wg,'AMI ID',extra='dashed=1;entryX=1;entryY=0.8;',pts=((1292,755),(1060,755),(1060,602)))
xml='<mxfile host="app.diagrams.net"><diagram id="vod" name="Architecture"><mxGraphModel dx="1700" dy="1050" grid="1" gridSize="10" guides="1" page="1" pageWidth="1700" pageHeight="1050" math="0" shadow="0"><root><mxCell id="0"/><mxCell id="1" parent="0"/>'+''.join(cells)+'</root></mxGraphModel></diagram></mxfile>'
# 결과: 같은 폴더의 architecture.drawio를 덮어쓰고, PNG 렌더링용 뷰어 URL을 출력한다
import os,zlib,base64,urllib.parse
here=os.path.dirname(os.path.abspath(__file__))
open(os.path.join(here,'architecture.drawio'),'w').write(xml)
d=zlib.compressobj(9,zlib.DEFLATED,-15); comp=d.compress(urllib.parse.quote(xml,safe="~()*!.'-_").encode())+d.flush()
print('https://viewer.diagrams.net/?highlight=0000ff&nav=0&toolbar=&border=20#R'+urllib.parse.quote(base64.b64encode(comp).decode(),safe=''))
