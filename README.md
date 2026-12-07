# ▶ VOD Encoding Pipeline

> 클라우드컴퓨팅(2026-2) 기말 개인 프로젝트
> 영상을 올리면 **SQS 대기열**을 거쳐 **오토스케일링되는 EC2 워커들**이 720p/480p/360p·HLS와 썸네일로 변환하고, 브라우저에서 바로 재생할 수 있게 배포하는 영상 처리 파이프라인. (유튜브 업로드 처리와 같은 구조)

### [▶ 발표 슬라이드 보기](https://junseung0526.github.io/vod-encoding-slides/) · [슬라이드 저장소](https://github.com/Junseung0526/vod-encoding-slides)

![아키텍처 다이어그램](docs/diagram/architecture.png)

**사용 AWS 서비스: 15개** (AWS Academy **Learner Lab**에서 쓸 수 있는 것만, CloudFront는 막혀서 제외). 목록은 [02-아키텍처](docs/02-아키텍처.md)에 있다.

## 현재 상태 (2026-12-03)

- **Learner Lab용 정석 구조로 전환** (SQS+DLQ, API Gateway+Lambda, DynamoDB, 대기열 길이 기준 자동 확장). Learner Lab에 실제 배포해서 업로드·HLS·가짜 영상 거부·자동 확장(1→3→4대)·워커 교체·인코딩 중 장애 복구(시도 2)·DLQ 처리·자동 축소(4→1대)·알림 메일까지 확인 → [06-테스트-기록](docs/06-테스트-기록.md)
- 이전 샌드박스 버전(RDS 대기열 + ALB + CloudFront)으로는 업로드·HLS·자동 확장·장애 복구·메일까지 실제로 확인함
- 아키텍처 다이어그램: [PNG](docs/diagram/architecture.png) / [`docs/diagram/architecture.drawio`](docs/diagram/architecture.drawio) ([app.diagrams.net](https://app.diagrams.net)에서 열기)
- 발표용 화면 캡처: [`docs/screenshots/`](docs/screenshots/README.md) (01~15는 이전 샌드박스 버전, 16~ 새 버전)
- 발표 슬라이드: `docs/slides/slides.html`을 크롬으로 열고 F 전체 화면, ← → 넘기기, O 전체 보기, P 발표자 화면(대본·타이머), 숫자+Enter 이동. 백업 [`발표자료.pdf`](docs/slides/발표자료.pdf) (본편 14장 + 부록 17장)
- 남은 일: 시연 녹화, 발표 전날 재배포 → [05-할일](docs/05-할일.md)

## 이어서 작업하는 사람(또는 AI)에게

1. 먼저 읽기: [05-할일](docs/05-할일.md) → [02-아키텍처](docs/02-아키텍처.md) → [03-배포-가이드](docs/03-배포-가이드.md)의 "템플릿을 고칠 때 지킬 것"
2. Learner Lab 함정 요약 (자세한 건 [06-테스트-기록](docs/06-테스트-기록.md))
   - 템플릿은 **ASCII만** (한글은 `\uXXXX`/`&#x..;`로)
   - 역할은 만들 수 없음 → `LabRole`, `LabInstanceProfile`
   - **CloudFront 사용 불가**, 리전은 us-east-1/us-west-2만
   - Lambda 인라인 코드 4096자 미만, 템플릿 51,200바이트 이하
   - EC2 동시 9대까지 (템플릿 최대 4대)
   - 실습 화면 터미널 대신 콘솔의 **CloudShell** 사용
3. 고친 뒤 검증: [tests/README.md](tests/README.md) (로직 테스트 + `cfn-lint`)
4. 커밋은 파일마다 하나씩, 한국어 메시지

## 문서

| 문서 | 내용 |
|---|---|
| [docs/01-과제-요구사항.md](docs/01-과제-요구사항.md) | 평가 비율, 마감, 필수 조건, 채점표 |
| [docs/02-아키텍처.md](docs/02-아키텍처.md) | 서비스 15개와 쓰는 이유, 동작 흐름, 다이어그램 열기·내보내기 |
| [docs/03-배포-가이드.md](docs/03-배포-가이드.md) | 배포, 켜두기/삭제 기준, 템플릿 수정 시 주의점, 문제 해결 |
| [docs/04-시연-시나리오.md](docs/04-시연-시나리오.md) | 발표 순서(슬라이드 기준)와 시연 순서, 예상 질문 |
| [docs/05-할일.md](docs/05-할일.md) | 현재 상태와 남은 작업 |
| [docs/06-테스트-기록.md](docs/06-테스트-기록.md) | 로컬·실제 환경 테스트 결과, 배포 중 만난 문제와 해결 |
| [docs/slides/발표자료.pdf](docs/slides/발표자료.pdf) | 발표 슬라이드 본편 14장 + 부록(실제 화면 17장) (다시 만들기: `sh docs/slides/render.sh`) |

## 파일

```
vod-encoding-pipeline/
├── template.yaml        # 인프라 + 코드 전체 (CloudFormation, 이 파일 하나로 배포)
├── README.md
├── tests/               # 로직(moto)·HLS 테스트, 업로드 스크립트
│   └── media/           # 테스트 영상 생성 스크립트 (영상 파일은 git 제외)
└── docs/                # 01~06 문서
    ├── diagram/         # 아키텍처 다이어그램 (.drawio, .png, gen.py/render.sh)
    ├── screenshots/     # 발표용 화면 캡처 (README에 목록)
    └── slides/          # 발표 슬라이드 (slides.html → 발표자료.pdf, render.sh)
                         #   대본.txt는 로컬 전용 (git 제외)
```

## 한 줄 배포

Learner Lab 콘솔(us-east-1) → CloudFormation → 스택 생성 → `template.yaml` 업로드 → 스택 이름 `vod`, 이메일 입력 → 제출.
자세한 내용은 [배포 가이드](docs/03-배포-가이드.md)를 참고.
