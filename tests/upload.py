import json,sys,subprocess
B,f,name=sys.argv[1:4]
d=json.loads(subprocess.run(['curl','-s','-X','POST',f'{B}/api/upload?name={name}'],capture_output=True,text=True).stdout)
args=[]
for k,v in d['post']['fields'].items(): args+=['--form-string',f'{k}={v}']
code=subprocess.run(['curl','-s','-o','/dev/null','-w','%{http_code}',*args,'--form-string','Content-Type=video/mp4','-F',f'file=@{f}',d['post']['url']],capture_output=True,text=True).stdout
q=subprocess.run(['curl','-s','-X','POST',f"{B}/api/uploaded?job={d['job']}"],capture_output=True,text=True).stdout
print(d['job'],'s3',code,q)
