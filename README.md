# K-again Backend

AI 기반 관광지 이미지 추천 시스템 백엔드

---

## 프로젝트 소개

K-again은 사용자가 업로드한 이미지를 분석하여 유사한 관광지를 추천하는 AI 기반 관광 추천 서비스입니다.

이미지는 DINOv3 모델을 이용하여 임베딩으로 변환되며, ChromaDB에서 유사한 관광지 이미지를 검색합니다. 검색된 결과를 바탕으로 한국관광공사 TourAPI를 호출하여 관광지의 상세 정보를 제공합니다.

---

## 주요 기능

- 이미지 기반 관광지 추천
- DINOv3 기반 이미지 특징 추출
- ChromaDB 벡터 검색
- TourAPI 연동 관광지 상세 정보 제공
- REST API 제공(FastAPI)

---

## 시스템 구성

```
Client
    │
    ▼
FastAPI
    │
    ├── SearchService
    │      │
    │      ▼
    │   DINOv3
    │      │
    │      ▼
    │   ChromaDB
    │
    └── PlaceService
           │
           ▼
        TourAPI
```

---

## 기술 스택

| 분야 | 사용 기술 |
|------|-----------|
| Language | Python 3.11 |
| Framework | FastAPI |
| AI Model | DINOv3 |
| Vector DB | ChromaDB |
| API | Korea Tourism API |
| Image Processing | Pillow |
| Deep Learning | PyTorch |
| HTTP | Requests |

---

## 프로젝트 구조

```text
backend/
│
├── app/
│   ├── api/
│   ├── services/
│   ├── db/
│   ├── models/
│   ├── core/
│   └── main.py
│
├── dataset/
├── Tourism_VectorDB/
├── requirements.txt
├── README.md
├── ARCHITECTURE.md
├── DATABASE.md
├── MODEL.md
└── API.md
```

---

## 실행 방법

### 1. 저장소 클론

```bash
git clone https://github.com/HaYeongJIN/K-again-backend.git
cd K-again-backend
```

### 2. 가상환경 생성

```bash
python -m venv venv
```

Windows

```bash
venv\Scripts\activate
```

Linux / macOS

```bash
source venv/bin/activate
```

### 3. 패키지 설치

```bash
pip install -r requirements.txt
```

### 4. 환경 변수 설정

`.env` 파일을 생성한 후 TourAPI 서비스 키를 등록합니다.

```text
TOUR_API_KEY=YOUR_API_KEY
```

### 5. 서버 실행

```bash
uvicorn app.main:app --reload
```

기본 주소

```
http://localhost:8000
```

Swagger

```
http://localhost:8000/docs
```

---

## 프로젝트 문서

| 문서 | 설명 |
|------|------|
| ARCHITECTURE.md | 시스템 아키텍처 |
| DATABASE.md | ChromaDB 구조 |
| MODEL.md | AI 모델 및 검색 과정 |
| API.md | REST API 명세 |

---

## 개발 현황

### 완료

- 관광지 데이터셋 구축
- DINOv3 이미지 임베딩 생성
- ChromaDB 구축
- 이미지 기반 유사도 검색
- TourAPI 연동
- FastAPI REST API 구현

### 진행 예정

- Google OAuth 로그인
- JWT 기반 사용자 인증
- 벡터 검색 성능 최적화
- 검색 결과 재정렬(Re-ranking)
- 메타데이터 기반 검색 최적화
- 이미지 + 텍스트 기반 검색

---

## 라이선스

본 프로젝트는 공모전 출품을 위한 프로젝트입니다.