# 발표용 화면 캡처

01~15: 2026-12-02 이전 샌드박스 버전(스택 `vod-encoding`, RDS·ALB·CloudFront)에서 찍음. 16~: Learner Lab 새 버전(스택 `vod`). 슬라이드에 바로 쓸 수 있게 이름 앞에 번호를 붙였다.

| 파일 | 내용 | 슬라이드에서 쓸 곳 |
|---|---|---|
| `01-관리화면.png` | 관리 화면 전체 (완료 4, 실패 1) | 결과 화면 소개 |
| `02-HLS-720p.png` / `03-HLS-360p.png` | 같은 장면을 720p·360p로 재생. 360p에서 물결무늬 | HLS 화질 자동 전환 (두 장 나란히) |
| `04-S3-HLS-파일.png` | S3 `outputs/<작업ID>/hls/` 파일 목록 | 결과물이 어떻게 저장되는지 |
| `05-CloudFormation-리소스.png` | 스택 리소스 41개 CREATE_COMPLETE | 파일 하나로 전체 배포 (IaC) |
| `06-CloudFormation-이벤트.png` | 스택 생성 이벤트 | IaC 보조 |
| `07-CloudFormation-출력.png` | 출력값 (SiteUrl 등) | 배포 결과 |
| `08-AutoScaling-그룹-2대.png` | 워커 그룹 1→2대 | 자동 확장 시작 |
| `09-CloudFront-경로별-동작.png` | `api/*`는 ALB(캐시 끔), 나머지는 S3(캐시) | CloudFront 설계 |
| `10-RDS-작업대기열DB.png` | RDS MySQL (db.t3.micro) | 작업 대기열 |
| `11-Lambda-S3트리거.png` | 검증 Lambda ← S3 트리거 | 서버리스 검증 |
| `12-S3-수명주기-Glacier.png` | `archive-originals` 규칙 → Glacier | 비용 절감 |
| `13-관리화면-오토스케일링.png` | 워커 2대가 CPU 100%로 동시에 인코딩, 대기 4 | 자동 확장 중 화면 |
| `14-AutoScaling-활동기록.png` | 알람 → 1→2→4대, 종료된 워커 자동 교체 | **자동 확장·장애 복구 증거** |
| `15-관리화면-워커4대-장애복구.png` | 워커 4대, 종료 테스트 후 작업 이어받기(시도 2) | 장애 복구 결과 |
| `16-메일구독요청.png` | SNS 구독 확인 화면 | 알림(SNS) |
| `17-메일구독성공.png` | SNS 구독 완료 (`vod-AlertTopic`) | 알림(SNS) |

