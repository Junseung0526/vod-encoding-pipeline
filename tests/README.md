# tests

## test_logic.py — API·워커 로직 (배포 없이)

`template.yaml` 안의 `/opt/api.py`, `/opt/worker.py`를 꺼내 **실제 MySQL(Docker) + 가짜 S3(moto)**로 실행한다.

```bash
python3 -m venv .venv && .venv/bin/pip install boto3 'moto[s3]' pymysql cfn-lint
docker run -d --rm --name vodmysql -e MYSQL_ROOT_PASSWORD=pw -e MYSQL_DATABASE=vod \
  -e MYSQL_USER=vodadmin -e MYSQL_PASSWORD=testpass1 -p 13306:3306 mysql:8.0
until docker exec vodmysql mysqladmin ping -uroot -ppw --silent; do sleep 2; done; sleep 3
.venv/bin/python tests/test_logic.py      # → all tests ok
python3 tests/test_hls.py                # HLS 출력 (로컬 ffmpeg 필요) → hls test ok
.venv/bin/cfn-lint template.yaml          # 오류 0, 경고 W1011(DB 비밀번호 파라미터)은 의도된 것
docker stop vodmysql
```

## upload.py — 배포된 환경에 영상 1개 올리기

```bash
python3 tests/upload.py https://<SiteUrl> /path/video.mp4 name.mp4
# → <작업ID> s3 204 {"job": ...}
```

부하 테스트: `ffmpeg -f lavfi -i "testsrc2=duration=30:size=1920x1080:rate=30,noise=alls=30:allf=t" -f lavfi -i sine=duration=30 -c:v libx264 -preset ultrafast -crf 35 -pix_fmt yuv420p -c:a aac -shortest heavy.mp4`로 만든 영상을 10번 올리면 약 4~6분 뒤 워커가 4대까지 는다.
