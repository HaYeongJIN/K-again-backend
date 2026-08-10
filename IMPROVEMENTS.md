# Backend Improvements & Review Items

> 이 문서는 현재 Backend 코드와 프로젝트 아키텍처 문서를 비교하여 확인된 **수정 필요 사항과 개선 가능 사항**을 기록합니다.
>
> 이 문서의 목적은 문제를 발견 즉시 임의로 수정하는 것이 아니라, 변경 전 검토 대상과 우선순위를 명확히 하는 것입니다.

---

## 1. 우선순위 기준

| 우선순위 | 의미 |
|---|---|
| 🔴 High | 보안, 데이터 노출, 운영 안정성 또는 아키텍처 위반 가능성이 높아 우선 수정 필요 |
| 🟡 Medium | 현재 동작에는 문제가 없을 수 있으나 구조/성능/유지보수 측면에서 개선 권장 |
| 🟢 Low | 기능에 직접적인 영향은 적으며 리팩터링 또는 장기 개선 대상 |

---

# 2. 수정 필요 사항

## 🔴 2.1 `search.py`의 비즈니스 로직을 Service Layer로 이동

### 현재 상태

`app/api/search.py`에서 이미지 파일을 읽은 뒤 `recommend()`를 호출하고, 검색 결과마다 `fetch_place_detail()`을 직접 호출하여 TourAPI 상세 정보를 결합합니다.

```text
API Layer
 ├── 이미지 변환
 ├── recommend()
 ├── TourAPI 호출
 ├── 검색 결과 수정
 └── Response 반환
```

### 문제

현재 `ARCHITECTURE.md`는 API Layer를 HTTP 요청/응답 처리 중심으로 정의하고, 비즈니스 로직은 Service Layer에서 수행하도록 설명합니다.

검색 결과에 TourAPI 상세 정보를 결합하는 작업은 비즈니스 로직에 해당하므로 Router에 남겨두면 API Layer의 책임이 커집니다.

### 개선 방향

```text
API
 ↓
Recommendation Service
 ↓
Embedding
 ↓
ChromaDB Search
 ↓
Place Service / TourAPI
 ↓
SearchResponse
```

`search.py`는 입력 파일을 전달하고 Service가 반환한 결과를 응답하는 역할에 집중하도록 변경하는 것을 권장합니다.

---

## 🔴 2.2 TourAPI 요청 URL 로그에서 API Key 노출 가능성 제거

### 현재 상태

`app/services/place_service.py`에서 다음과 같은 디버그 출력이 존재합니다.

```python
print("Request URL:", response.request.url)
```

TourAPI의 `serviceKey`는 query parameter로 전달되므로 요청 URL에 포함될 수 있습니다.

### 문제

운영 환경의 로그에 API Key가 노출될 가능성이 있습니다.

### 개선 방향

- 요청 URL 전체를 로그로 출력하지 않습니다.
- 필요한 경우 host, endpoint, status code 등 비밀값이 없는 정보만 기록합니다.
- `print()` 대신 프로젝트 표준 logging을 사용합니다.

### 우선순위

**즉시 수정 권장**

---

## 🔴 2.3 `map.py`의 예외를 모두 500으로 변환하고 내부 오류를 그대로 반환

### 현재 상태

`app/api/map.py`는 `MapService.get_directions()`의 모든 예외를 다음과 같이 처리합니다.

```python
except Exception as e:
    raise HTTPException(
        status_code=500,
        detail=str(e)
    )
```

### 문제

- 외부 API 오류, 입력 오류, 내부 오류를 모두 500으로 처리합니다.
- `str(e)`를 클라이언트에 그대로 전달하므로 내부 구현 정보가 노출될 수 있습니다.
- 오류 종류에 따른 적절한 상태 코드 구분이 어렵습니다.

### 개선 방향

Service Layer에서 오류 종류를 구분하고 API Layer에서는 사용자에게 필요한 안전한 오류 메시지만 반환하도록 개선합니다.

예:

```text
잘못된 입력       → 400
외부 API 오류     → 502/503
서버 내부 오류    → 500
```

실제 상태 코드는 최종 API 계약에 맞춰 결정합니다.

---

# 3. 구조 개선 사항

## 🟡 3.1 인증의 JWT 검증 로직을 API Router에서 분리

### 현재 상태

`app/auth/api/auth.py`의 `/auth/me`에서 다음 작업을 직접 수행합니다.

- Authorization Header 검사
- Bearer Token 추출
- JWT 검증
- `user_id` 추출
- 사용자 조회

### 문제

인증 Router에 HTTP 처리뿐 아니라 인증 비즈니스/보안 로직이 함께 존재합니다.

### 개선 방향

FastAPI dependency 또는 별도의 인증 service/dependency를 사용하여 다음 구조로 분리하는 것을 권장합니다.

```text
/auth/me
   ↓
Authentication Dependency
   ↓
JWT Verification
   ↓
Current User
   ↓
AuthService
```

단, 현재 인증 API가 안정적으로 동작하고 있는 만큼 **기능 변경과 함께 무리하게 진행하지 않고 별도의 리팩터링 작업으로 처리**합니다.

---

## 🟡 3.2 DINOv3 모델 초기화 상태 검증 강화

### 현재 상태

모델과 processor는 module-level 변수로 한 번 초기화한 후 getter를 통해 사용합니다.

```python
_processor = None
_model = None
```

서버 startup에서 `initialize_embedding_model()`이 실행됩니다.

### 문제

정상 startup이 실행되지 않거나 초기화에 실패한 상태에서 `get_processor()` / `get_model()`이 호출되면 `None`이 반환될 수 있습니다.

### 개선 방향

- 초기화되지 않은 경우 명확한 예외를 발생시킵니다.
- startup 실패를 서버 시작 실패로 명확하게 처리합니다.
- 모델 준비 상태를 health check에서 확인하는 방안을 검토합니다.

---

## 🟡 3.3 DINOv3 GPU/CPU 실행 전략 명시

### 현재 상태

현재 DINOv3 모델과 입력 tensor에 별도의 `device` 이동이 없습니다. 따라서 기본적으로 CPU에서 inference가 수행됩니다.

### 문제

DINOv3 Large 모델은 이미지 검색 요청마다 inference가 필요하므로 CPU 환경에서는 응답 시간이 길어질 수 있습니다.

### 개선 방향

배포 서버의 실제 GPU 제공 여부를 확인한 후 다음을 결정합니다.

```text
GPU 사용 가능
    → CUDA device 사용

GPU 없음
    → CPU 유지 + 성능 측정/최적화
```

무조건 GPU 코드를 추가하기보다 **현재 Azure VM 사양과 실제 latency를 먼저 측정한 뒤 결정**합니다.

---

## 🟡 3.4 FastAPI startup 초기화 방식 정리

### 현재 상태

`app/main.py`에서 `@app.on_event("startup")`을 이용해 다음 초기화를 수행합니다.

```text
ChromaDB
DINOv3
User DB
```

### 개선 방향

현재 기능을 깨뜨리지 않는 범위에서 FastAPI lifespan 기반 초기화 구조로 통합하는 것을 검토합니다.

이 작업은 ChromaDB와 DINOv3의 수명주기를 명확하게 관리할 필요가 생겼을 때 진행합니다.

---

# 4. 성능 개선 사항

## 🟡 4.1 검색 요청마다 TourAPI를 순차 호출하는 구조 개선

### 현재 상태

`/search`에서 ChromaDB 검색 결과 각각에 대해 `fetch_place_detail()`을 호출합니다.

현재 Top-K는 5이므로 한 번의 이미지 검색에서 최대 5개의 TourAPI 요청이 발생할 수 있습니다.

### 문제

전체 검색 응답 시간이 외부 API 요청 시간에 영향을 받습니다.

```text
ChromaDB
   ↓
1번 TourAPI
   ↓
2번 TourAPI
   ↓
3번 TourAPI
   ↓
4번 TourAPI
   ↓
5번 TourAPI
   ↓
Response
```

### 개선 방향

- 비동기 HTTP 클라이언트 사용 검토
- 병렬 요청 검토
- 상세 정보 캐싱 검토
- 검색 단계에서 반드시 필요한 필드와 상세 화면에서 필요한 필드 분리 검토

단, TourAPI 호출 제한과 실제 응답 시간을 측정한 후 적용합니다.

---

## 🟢 4.2 TourAPI 상세정보 캐싱

동일 관광지의 상세 정보는 여러 사용자가 반복해서 조회할 가능성이 있으므로 서버 캐시를 검토할 수 있습니다.

예:

```text
content_id
    ↓
Cache Hit → 즉시 반환

Cache Miss
    ↓
TourAPI
    ↓
Cache 저장
```

캐시 만료 정책과 데이터 최신성 요구사항을 먼저 결정해야 합니다.

---

## 🟢 4.3 이미지 검색 결과 캐싱

동일 이미지가 반복적으로 검색되는 경우 embedding 또는 검색 결과를 캐싱할 수 있습니다.

다만 이미지 자체를 저장하지 않는 현재 데이터 정책과 개인정보/저장 정책을 고려하여 적용 여부를 결정합니다.

---

# 5. 로깅 및 운영 개선

## 🔴 5.1 `print()` 기반 운영 로그를 logging으로 통합

현재 여러 서비스에서 `print()`를 사용합니다.

예:

```text
ChromaDB Connected
DINOv3 Large Ready
TourAPI Request Error
Request URL
Status Code
```

### 개선 방향

Python `logging`을 사용하여 다음을 구분합니다.

```text
INFO
WARNING
ERROR
```

운영 로그에는 다음 정보를 남길 수 있습니다.

- 요청 endpoint
- 처리 시간
- 외부 API 상태
- 검색 결과 개수
- 예외 종류

단, API Key, OAuth Secret, JWT, 사용자 개인정보 등 민감정보는 로그에 기록하지 않습니다.

---

# 6. API 안정성 개선

## 🟡 6.1 업로드 이미지 검증 추가

현재 `/search`는 업로드 파일을 PIL Image로 바로 열어 RGB로 변환합니다.

### 개선 방향

다음 검증을 추가하는 것을 검토합니다.

- Content-Type 검증
- 지원 이미지 형식 검증
- 파일 크기 제한
- 이미지 해상도 제한
- 손상된 이미지 예외 처리

목적은 잘못된 입력이 모델 inference까지 전달되는 것을 방지하는 것입니다.

---

## 🟡 6.2 검색 실패 시 부분 결과 처리 정책 결정

현재 검색 결과 각각에 대해 TourAPI 상세 조회를 수행합니다.

특정 content ID의 상세 조회가 실패할 경우 전체 `/search` 요청이 실패할 수 있는 구조인지 확인하고, 다음 중 정책을 결정해야 합니다.

```text
A. 하나라도 실패하면 전체 실패
B. 실패한 관광지만 제외하고 나머지 반환
C. 검색 결과는 유지하고 상세 정보만 일부 비워 반환
```

공모전 사용자 경험을 고려해 최종 정책을 결정합니다.

---

# 7. 테스트 개선 사항

## 🟡 7.1 Service Layer 단위 테스트 확대

우선 테스트 대상:

- `embedding_service`
- `search_service`
- `place_service`
- `recommendation_service`
- `AuthService`
- `MapService`

외부 API는 실제 API에 의존하지 않고 mock을 사용하는 테스트를 우선합니다.

---

## 🟡 7.2 API Integration Test 추가

다음 endpoint의 정상/실패 케이스를 검증합니다.

```text
POST /search
GET /places/{content_id}
GET /map/directions
POST /auth/google/login
GET /auth/me
```

특히 다음을 확인합니다.

- 잘못된 입력
- 외부 API 오류
- 인증 실패
- 정상 응답 schema
- HTTP status code

---

# 8. 현재 기능과 향후 기능 분리

현재 구현된 기능과 향후 예정 기능을 문서와 코드에서 명확히 구분해야 합니다.

### 현재 구현

- 이미지 기반 DINOv3 embedding
- ChromaDB 이미지 검색
- TourAPI 관광지 상세 조회
- Google/Naver OAuth
- JWT
- Naver Map Directions

### 향후 구현

- 텍스트 검색
- Image + Text Ensemble
- Reranking
- 주변 관광지/음식점/편의시설
- 카카오 로그인
- Refresh Token
- Role 관리
- Docker 배포

향후 기능을 구현할 때 기존 Service/API 구조를 우선 활용하고, 새로운 Layer나 구조를 만들 경우 먼저 아키텍처 문서를 갱신하고 검토합니다.

---

# 9. 권장 작업 순서

현재 코드 기준으로 다음 순서를 권장합니다.

```text
1. 🔴 로그에서 API Key 노출 가능성 제거
        ↓
2. 🔴 Map 오류 처리 및 내부 오류 노출 개선
        ↓
3. 🔴 Search 비즈니스 로직 Service 이동
        ↓
4. 🟡 이미지 입력 검증
        ↓
5. 🟡 Service / API 테스트 추가
        ↓
6. 🟡 TourAPI 호출 성능 개선
        ↓
7. 🟡 DINOv3 device/latency 측정 및 최적화
        ↓
8. 🟢 인증/수명주기 리팩터링
        ↓
9. 🟢 캐싱 및 운영 최적화
```

---

# 10. 변경 원칙

이 문서에 기록된 항목은 **현재 코드가 잘못되었다는 의미와 동일하지 않습니다.** 기능을 정상적으로 수행하면서도 구조, 보안, 성능, 유지보수 측면에서 개선할 수 있는 후보를 기록한 것입니다.

특히 다음 원칙을 유지합니다.

- 기존 API 계약을 임의로 변경하지 않습니다.
- Android와 Backend의 책임을 섞지 않습니다.
- 기능 추가를 위해 기존 아키텍처를 임의로 무너뜨리지 않습니다.
- 구조 변경 전 현재 구현과 문서를 먼저 확인합니다.
- 보안 관련 변경은 기능 변경보다 우선 검토합니다.
- 개선 사항은 하나의 큰 리팩터링으로 묶지 않고 작은 단위로 검증합니다.