#!/bin/sh
# 테스트 영상 생성기 (ffmpeg만 있으면 됨). 영상 파일은 크니까 git에 안 올리고 이 스크립트로 다시 만든다.
# 모두 1080p 원본 · 20초 · 소리 포함 · 최대 8Mbps(약 20MB). 화질(720p/480p/360p)에 따라 차이가 눈에 띄도록 고른 패턴들.
set -e
cd "$(dirname "$0")"
A="-f lavfi -i sine=frequency=440:sample_rate=48000"
V="-t 20 -c:v libx264 -preset veryfast -crf 20 -maxrate 8M -bufsize 16M -pix_fmt yuv420p -c:a aac -shortest -movflags +faststart"

# 1) 동심원 패턴: 해상도가 낮을수록 줄무늬가 뭉개지고 물결(모아레)이 생김 → 화질 차이가 가장 잘 보임
ffmpeg -y -loglevel error -f lavfi -i "zoneplate=size=1920x1080:rate=30:kx2=256:ky2=256:kt2=1" $A $V 01-zoneplate.mp4
# 2) 프랙탈 확대: 가는 경계선과 색 디테일, 움직임 → 360p에서 경계가 흐려짐
ffmpeg -y -loglevel error -f lavfi -i "mandelbrot=size=1920x1080:rate=30:end_scale=0.01" $A $V 02-mandelbrot.mp4
# 3) 생명 게임: 1픽셀 셀 → 720p에선 점이 보이고 360p에선 회색으로 뭉개짐
ffmpeg -y -loglevel error -f lavfi -i "life=size=1920x1080:rate=30:ratio=0.2:mold=10:death_color=#101820:life_color=#e8f0ff" $A $V 03-life.mp4
# 4) 세로 영상(1080x1920): 가로세로 비율 유지(scale=-2) 확인용
ffmpeg -y -loglevel error -f lavfi -i "testsrc2=size=1080x1920:rate=30" $A $V 04-vertical.mp4
# 5) 무거운 영상: 매 프레임 노이즈 → 인코딩에 CPU를 오래 씀 → 오토스케일링 테스트용 (약 70MB, 한도 100MB)
ffmpeg -y -loglevel error -f lavfi -i "testsrc2=size=1920x1080:rate=30,noise=alls=60:allf=t" $A -t 20 -c:v libx264 -preset veryfast -b:v 28M -maxrate 28M -bufsize 56M -pix_fmt yuv420p -c:a aac -shortest 05-heavy.mp4
# 6) 가짜 영상: 확장자만 .mp4인 텍스트 → Lambda 검증에서 실패(FAILED) 처리되는지 확인용
printf 'this is not a video\n' > 06-not-a-video.mp4

ls -lh *.mp4
