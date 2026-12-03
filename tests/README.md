# tests

## test_logic.py — API·검사·DLQ Lambda와 워커 로직 (배포 없이)

`template.yaml` 안의 Lambda 코드 3개(ApiFn·ValidateFn·DeadLetterFn)와 `/opt/worker.py`를 꺼내 **가짜 AWS(moto: S3·SQS·DynamoDB·Auto Scaling)**로 실행한다.
업로드 → 검사 → 대기열 → 2번 재시도 후 3번째 실패, 중복 메시지 무시, DLQ 처리, 워커 종료까지 확인한다.

```bash
python3 -m venv .venv && .venv/bin/pip install boto3 'moto[s3,sqs,dynamodb,autoscaling,ec2]' cfn-lint
.venv/bin/python tests/test_logic.py      # → all tests ok
python3 tests/test_hls.py                # HLS 출력 (로컬 ffmpeg 필요) → hls test ok
.venv/bin/cfn-lint template.yaml          # 오류·경고 0
```

## upload.py — 배포된 환경에 영상 1개 올리기

```bash
python3 tests/upload.py https://<SiteUrl> /path/video.mp4 name.mp4
# → <작업ID> s3 204 {"job": ...}
```

부하 테스트: `ffmpeg -f lavfi -i "testsrc2=duration=30:size=1920x1080:rate=30,noise=alls=30:allf=t" -f lavfi -i sine=duration=30 -c:v libx264 -preset ultrafast -crf 35 -pix_fmt yuv420p -c:a aac -shortest heavy.mp4`로 만든 영상을 10번 올리면 대기열에 쌓인 수를 보고 몇 분 안에 워커가 4대까지 는다.

## 테스트 영상

`sh tests/media/make_samples.sh` → `tests/media/`에 영상 6개 생성 (ffmpeg 필요, 약 1분, git에는 안 올라감)

| 파일 | 용도 |
|---|---|
| `01-zoneplate.mp4` | 동심원 줄무늬. 낮은 화질에서 물결무늬가 생겨 **화질 차이가 가장 잘 보임** (HLS 화질 전환 시연용) |
| `02-mandelbrot.mp4` | 프랙탈 확대. 가는 경계선이 360p에서 흐려짐 |
| `03-life.mp4` | 1픽셀 점 패턴. 720p에선 점, 360p에선 뭉개짐 |
| `04-vertical.mp4` | 세로 영상(1080x1920). 비율 유지 확인 |
| `05-heavy.mp4` | 노이즈 영상(약 70MB). 인코딩이 오래 걸려 오토스케일링 테스트용 |
| `06-not-a-video.mp4` | 확장자만 mp4인 글자 파일. 실패(FAILED) 처리·실패 메일 확인용 |

업로드: `python3 tests/upload.py https://<SiteUrl> tests/media/01-zoneplate.mp4 01-zoneplate.mp4` (또는 관리 화면에 끌어다 놓기)
