구글의 **Antigravity**(가상의 차세대 개발 환경 혹은 프로젝트 명칭으로 해석)를 기반으로, **Python, Streamlit, Gemini API, GitHub Storage**를 융합한 **'AI 뉴스룸 개발 명세서'**를 작성해 드립니다.

이 문서를 리포지토리의 `README.md`나 개발 기획서로 바로 사용하실 수 있습니다.

---

# 📋 프로젝트 명세서: AI 기반 나만의 IT 뉴스룸 (Antigravity Project)

## 1. 프로젝트 개요
*   **프로젝트명:** Personal IT Newsroom (AI Daily Briefing)
*   **핵심 가치:** 흩어져 있는 IT 뉴스를 RSS로 수집하고, Gemini AI를 통해 3일간의 흐름을 단 1장의 토픽별 보고서로 요약하여 제공.
*   **운영 방식:** DB 없이 GitHub 리포지토리를 JSON 저장소로 활용하는 Serverless 아키텍처.

## 2. 기술 스택 (Tech Stack)
*   **Development environment:** Google Antigravity
*   **Language:** Python 3.10+
*   **Framework:** Streamlit (Web UI)
*   **AI Engine:** Google Gemini 1.5 Flash (Multimodal & Fast Processing)
*   **Data Parsing:** Feedparser (RSS XML handling)
*   **Storage (DB-less):** GitHub Repo (JSON storage via PyGithub)
*   **Deployment:** Streamlit Cloud

## 3. 핵심 기능 (Key Features)

### A. 메인 뉴스룸 화면 (Main View)
*   **최신 우선 노출:** 접속 시 가장 최신 날짜의 AI 분석 보고서를 메인 섹션에 로드.
*   **히스토리 내비게이션:** 사이드바의 날짜 선택기를 통해 과거 날짜별 브리핑 조회 가능.
*   **1장 보고서 구성:** 
    *   토픽별 그룹화 (예: AI/LLM, 반도체, Tech 트렌드 등).
    *   핵심 내용 요약.
    *   **참조 링크:** 분석에 사용된 원문 기사 제목과 URL을 포함하여 신뢰도 확보.

### B. 관리자 대시보드 (Admin Dashboard)
*   **RSS 관리:** 뉴스 소스(RSS URL) 추가 및 삭제.
*   **수집 및 분석 트리거:** 
    *   버튼 클릭 시 등록된 모든 RSS 피드 순회.
    *   **3일 규칙:** 현재 시간 기준 최근 72시간 이내 발행된 기사만 추출.
*   **AI 분석 실행:** 수집된 텍스트 데이터를 Gemini 1.5 Flash에 전달하여 마크다운 보고서 생성.
*   **통계 확인:** JSON에 저장된 누적 접속자 수 및 날짜별 방문 그래프 시각화.

## 4. 데이터 스키마 (JSON Data Structure)

### `feeds.json` (RSS 소스 관리)
```json
[
  {"name": "매체명", "url": "https://rss.url/xml"}
]
```

### `news_db.json` (분석 결과 저장)
```json
{
  "2023-10-27": "### 🚀 오늘의 AI 토픽... [기사](https://...)",
  "2023-10-26": "### 📱 모바일 트렌드... [기사](https://...)"
}
```

### `stats.json` (로그 및 통계)
```json
{
  "total_views": 1250,
  "daily_views": {"2023-10-27": 45, "2023-10-26": 30}
}
```

## 5. AI 프롬프트 엔지니어링 (Prompt Logic)
Gemini 1.5 Flash 모델에 전달될 시스템 명령어:
> "너는 전문 IT 시니어 기자다. 주어진 3일간의 뉴스 데이터를 바탕으로 '오늘의 IT 보고서'를 마크다운 형식으로 작성하라. 반드시 관련 주제별(Topic)로 내용을 묶고, 각 요약 끝에는 참고한 기사의 제목과 [URL]을 명시하라. 전체 분량은 A4 1장 내외의 가독성 좋은 스타일로 작성하라."

## 6. 개발 및 배포 워크플로우

1.  **Antigravity 환경 설정:** 
    *   `google-generativeai`, `streamlit`, `PyGithub`, `feedparser` 라이브러리 설치.
2.  **GitHub Storage 연동:** 
    *   GitHub Personal Access Token(PAT) 발급.
    *   `github_storage.py`를 구현하여 JSON 읽기/쓰기 모듈화.
3.  **UI/UX 개발:** 
    *   `app.py`에 메인 화면과 관리자 탭 구성.
4.  **수집 로직 구현:** 
    *   `datetime` 라이브러리를 이용해 3일 이내 기사 필터링 로직 최적화.
5.  **배포:** 
    *   Streamlit Cloud에 리포지토리 연결.
    *   Secrets 환경 변수에 `GITHUB_TOKEN`, `GOOGLE_API_KEY` 등록.

## 7. 향후 확장 계획
*   **이미지 생성:** 뉴스 요약에 맞는 AI 이미지를 생성하여 리포지토리 커버로 사용.
*   **자동화:** GitHub Actions를 활용해 매일 아침 특정 시간에 자동 수집 및 분석 실행.

---

### 💡 개발자 참고사항 (Antigravity 특이사항)
*   Antigravity 환경에서는 구글 클라우드 리소스와의 연동이 매우 빠르므로, Gemini API 호출 시 응답 지연(Latency)을 최소화하기 위해 **Streamlit의 Cache 기능을 적극 활용**할 것.
*   파일 입출력 시 GitHub API의 Rate Limit을 고려하여, 대시보드 저장 버튼 클릭 시에만 쓰기 작업이 발생하도록 설계함.