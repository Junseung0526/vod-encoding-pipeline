import json,sys,subprocess
B,f,name=sys.argv[1:4]
d=json.loads(subprocess.run(['curl','-s','-X','POST',f'{B}/api/upload?name={name}'],capture_output=True,text=True).stdout)
args=[]
for k,v in d['post']['fields'].items(): args+=['--form-string',f'{k}={v}']
code=subprocess.run(['curl','-s','-o','/dev/null','-w','%{http_code}',*args,'--form-string','Content-Type=video/mp4','-F',f'file=@{f}',d['post']['url']],capture_output=True,text=True).stdout
print(d['job'],'s3',code)  # 204 = 업로드 성공, 이후 Lambda가 검사해서 대기열(SQS)에 넣음
