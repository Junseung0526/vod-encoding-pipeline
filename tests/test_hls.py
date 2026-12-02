# HLS 출력 테스트: 템플릿 안 워커의 encode()를 실제 ffmpeg로 돌려 HLS 파일·업로드 순서 확인 (S3는 가짜). 실행: python3 tests/test_hls.py
import re, os, sys, json, subprocess, tempfile
T=open(sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(__file__),'..','template.yaml')).read()
w=T.split("cat > /opt/worker.py <<'EOF'\n")[1].split("\n            EOF")[0]
w='\n'.join(l[12:] for l in w.split('\n'))
src=re.search(r"\ndef encode\(job\):\n(?:    .*\n|\n)+", w).group(0)
out=tempfile.mkdtemp(); up={}
class S3:
    def download_file(self,b,k,p): subprocess.run(['ffmpeg','-y','-loglevel','error','-f','lavfi','-i','testsrc=size=1280x720:rate=30','-f','lavfi','-i','sine','-t','12','-c:v','libx264','-c:a','aac','-shortest','-f','mp4',p],check=True)
    def upload_file(self,p,b,k,ExtraArgs): 
        dst=os.path.join(out,k); os.makedirs(os.path.dirname(dst),exist_ok=True); open(dst,'wb').write(open(p,'rb').read()); up[k]=ExtraArgs['ContentType']
g=dict(os=os,subprocess=subprocess,tempfile=tempfile,s3=S3(),BUCKET='b',RENDITIONS=[('720p',720),('480p',480),('360p',360)])
exec(src,g); g['encode']('job1')
keys=list(up); print(len(keys),'files; last =',keys[-1])
assert keys[-1]=='outputs/job1/thumb.jpg'
assert up['outputs/job1/hls/master.m3u8']=='application/vnd.apple.mpegurl'
assert any(k.endswith('.ts') and up[k]=='video/mp2t' for k in keys)
m=os.path.join(out,'outputs/job1/hls/master.m3u8'); print(open(m).read())
r=subprocess.run(['ffprobe','-v','error','-show_entries','stream=height','-of','csv=p=0',m],capture_output=True,text=True); print('ffprobe heights:',r.stdout.split()); assert r.returncode==0
print(open(os.path.join(out,'outputs/job1/hls/480p.m3u8')).read()[:300]); print('OUT',out)
print('hls test ok')
