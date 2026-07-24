# Odoo Custom Addons — 인턴십 · 실무 포트폴리오

Blue Stone Solutions에서 **Odoo ERP 커스텀 모듈**을 설계·개발한 포트폴리오입니다.  
Python ORM, PostgreSQL, Odoo 프레임워크로 비즈니스 워크플로우를 분석하고 기능으로 구현했습니다.

> ⚠️ **고지 / Disclaimer**  
> 회사 내부·고객 프로젝트 소스 코드는 보안 및 상업적 목적의 자산이므로 **코드는 포함하지 않습니다.**  
> 아래 **실무 프로젝트**는 이력서용 요약만 기재하며,  
> 본 저장소의 모듈 파일들은 **인턴십 트레이닝(교육·실습) 목적**의 학습용 결과물입니다.

---

## Odoo ERP란?

**Odoo**는 영업, CRM, 구매, 재고, 회계, 인사, 제조 등 기업 운영에 필요한 기능을  
하나의 플랫폼에서 제공하는 **오픈소스 ERP(Enterprise Resource Planning) 소프트웨어**입니다.

- **모듈형 구조** — 필요한 앱만 설치·확장할 수 있어 비즈니스에 맞게 맞춤 구성이 가능합니다.
- **통합 데이터** — 부서·업무별로 흩어진 정보가 하나의 DB(PostgreSQL)에서 연결되어 흐릅니다.
- **커스터마이징** — Python ORM과 XML View로 표준 기능을 확장하거나, 신규 모듈을 직접 개발할 수 있습니다.

---

## 💼 실무 프로젝트

> 소스 코드는 공개할 수 없으며, 역할·성과 중심의 요약만 포함합니다.

### 1️⃣ 사내 PMS (Project Management System)

**Odoo 19** 기반 사내 PMS를 설계·개발하여 프로젝트 · 요구사항 · 기능 · 이슈 · 작업 · 회의록을  
하나의 업무 흐름으로 통합했습니다.

- 요구사항·기능·이슈 **계층 구조**와 작업 연계, 상태 전환, 유형 검증 로직으로 데이터 구조 오류·잘못된 업무 전환 방지
- **AI 기반 회의록** 관리 및 회의 항목 → 요구사항·기능·이슈·작업 **전환** 파이프라인 전달
- 사용자별 **오늘 작업** 목록, 진척률·투입시간 일괄 입력, 작업 이력 관리
- 오전/오후 업무 알림 **이메일 자동화** — KST 기준 복구 발송, 사용자별 발송 이력, 재시도·중복 방지로 크론 누락·중복 개선
- **고객 포털 · 외부 API**로 요구사항·기능·이슈·작업 조회·연동
- 한/영 **다국어**, 역할 기반 접근 제어, 외부 인력 권한 정책

### 2️⃣ Sales Goal Management (타사 영업 화면)

타사 영업 목표 관리의 설계된 WIREFRAME을 참고해 개발한 **Sales Goal Management** 모듈입니다.

- Annual / Monthly **영업 목표** 관리
- 영업사원별 판매 목표 · **고객별 목표** 관리
- 월별 매출 · 수익 · 수익률 **자동 계산**
- **Stretch Goal** 관리 테이블 구축 및 보고서 생성
- Kanban · List · Form View UI 구현
- **One2many** 기반 데이터 구조 설계
- **CRM Team** 연동으로 영업 조직 자동 동기화

---

## 📌 트레이닝 프로젝트 소개

본 저장소는 Odoo 19 환경에서 동작하는 커스텀 애드온들의 **학습·실습 결과물**입니다.  
표준 Odoo 모듈(CRM, Sales, Purchase, Inventory, Accounting, Approvals 등)을 확장하거나,  
비즈니스 요구사항에 맞춘 신규 애플리케이션을 처음부터 만들어 보며 ERP 커스터마이징 역량을 쌓았습니다.

### 🎯 학습 목표

- Odoo 모듈 구조(`models`, `views`, `security`, `data`, `wizards`, `reports`) 이해 및 구현
- Python ORM을 통한 데이터 모델링·비즈니스 로직 작성
- PostgreSQL 기반 트랜잭션·관계형 데이터 설계
- 결재·재고·자산·영업 등 실제 업무 파이프라인 분석 후 기능화
- **기업 운영 프로세스 이해** — CRM → 영업 → 구매/결재 → 재고 → 회계·자산으로 이어지는 업무 흐름 파악
- **모듈 간 상호작용** — `depends`, 모델 상속, 뷰 확장, 데이터 연동을 통한 모듈 간 협업 구조 설계
- Git을 활용한 버전 관리 및 협업 워크플로우
- Odoo 개발자 도구(디버거, 로그, 모듈 업그레이드 등) 활용
- **AI 협업 개발** — GPT(기획)·Claude MCP(운영)·Cursor(개발·배포)로 기획→구현→운영 사이클 단축

---

## 🛠️ 기술 스택

| 구분 | 기술 |
|------|------|
| 언어 | Python 3 |
| 프레임워크 | Odoo 19 (ORM, Views, Wizards, Reports, Cron) |
| 데이터베이스 | PostgreSQL |
| 프론트엔드 | XML Views, OWL / JS, SCSS (대시보드) |
| 협업·도구 | Git, GitLab, Odoo Dev Tools |
| AI | GPT (기획), Claude + MCP (운영), Cursor (개발·배포) |

---

## 📂 트레이닝 모듈 목록

### 1️⃣ 기초 · 학습용 애플리케이션

| 모듈 | 설명 |
|------|------|
| `real_estate` | Odoo 공식 튜토리얼 기반 부동산 앱. 모델·뷰·위자드·리포트·크론까지 end-to-end로 구현 |
| `bss_student` | 학생·반·과목·출석 관리 앱. 시퀀스, 메뉴, 접근 권한 구조 학습 |
| `bss_student_access_right` | 학생 모듈용 Record Rule / Access Right 확장 |
| `prototype` | 브랜치·메인 관계 테스트용 프로토타입 모듈 |

### 2️⃣ 영업 · CRM

| 모듈 | 설명 |
|------|------|
| `sales_customize` | 판매 주문 커스터마이징 — 고객 등급, 결재 라인, 승인 설정, 스케줄 액션 |
| `crm_sales_kpi` | CRM 영업 KPI 집계 및 OWL 기반 대시보드 UI |
| `crm_opp_automation` | CRM Opportunity 자동화 및 설정(Settings) 연동 |
| `crm_opp_kanban` | Opportunity Kanban 뷰 확장 (KPI·자동화 모듈과 연동) |

### 3️⃣ 구매 · 결재

| 모듈 | 설명 |
|------|------|
| `purchase_approval` | 구매 주문 다단계 결재 워크플로우, 결재 설정, 크론 |

### 4️⃣ 재고 · 제품

| 모듈 | 설명 |
|------|------|
| `low_stock_alert` | 재고 부족 시 메일 알림 (Cron + mail) |
| `product_export` | 제품 데이터 Import/Export 위자드 |
| `product_tag_variation` | 템플릿·변형(variant)별 제품 태그 적용 제어 |

### 5️⃣ 자산 관리

| 모듈 | 설명 |
|------|------|
| `asset_tracking` | 자산·지점·이동 이력을 관리하는 트래커 앱 |
| `asset_request` | 자산 요청·배정 위자드·리포트·보안 그룹 |
| `asset_reminder` | 자산 감가상각 관련 리마인더 알림 (Cron) |
| `asset_report` | 자산 요약 PDF/리포트 |
| `transfer_asset` | `account_asset` 기반 자산 이전(Transfer) 위자드 |

### 6️⃣ 회계

| 모듈 | 설명 |
|------|------|
| `customize_account` | 비용 카테고리별 Vendor Bill / General Ledger 필터·커스터마이징 |

---

## 🗂️ 디렉터리 구조 (일반 모듈)

```
모듈명/
├── __init__.py
├── __manifest__.py          # 의존성, 데이터 파일, 버전 정의
├── models/                  # Python ORM 모델 · 비즈니스 로직
├── views/                   # Form / Tree / Kanban / Menu XML
├── wizards/                 # TransientModel 기반 위자드
├── security/                # Access Rights, Record Rules
├── data/                    # Sequence, Cron, 마스터 데이터
├── reports/                 # QWeb / PDF 리포트
└── static/                  # JS, XML(QWeb), SCSS, 아이콘
```

---

## AI 활용 — 기획 · 운영 · 개발 파이프라인

**기획 → 운영 데이터 작업 → 개발·배포·디버깅**까지 AI를 역할별로 분리해 실무 속도에 맞게 활용했습니다.

```
[GPT] 기획 · 워크플로우 설계
   ↓
[Claude + 회사 MCP] 운영 접속 · 데이터 기입 · 현황 확인
   ↓
[Cursor] 모듈 개발 · 디버깅 · 운영 서버 반영
```

| 도구 | 역할 | 실제 활용 |
|------|------|-----------|
| **GPT** | 기획 · 업무 이해 | 기업 운영 프로세스·업무 파이프라인 분석, 요구사항을 워크플로우로 구조화, 모듈 설계 전 로직·상태 전이 정리 |
| **Claude + MCP** | 운영 · 데이터 | 회사에서 제공하는 MCP로 운영 환경에 접속, 마스터/업무 데이터 기입·조회, 화면·데이터 기준으로 구현 검증 |
| **Cursor** | 개발 · 배포 | Odoo 모듈 코딩·리팩토링, 에러 로그 기반 디버깅, 변경사항 정리 후 운영 서버 반영까지 일관된 개발 사이클 |

### 왜 이렇게 나눴는가

- **GPT** — “무엇을 만들지”보다 먼저 **왜 이렇게 흘러가는지**를 정리. 결재·재고·영업 등 도메인 워크플로우를 프로젝트로 정리하고 언어로 명확히 한 뒤 설계에 반영
- **Claude (MCP)** — IDE 밖 **운영 맥락**에 연결. 문서만 보고 추측하지 않고, 실제 운영 데이터·접속으로 요구사항과 구현을 맞춤
- **Cursor** — 분석한 워크플로우를 **코드와 서버 반영**으로 옮기는 실행 계층. 개발·디버깅·배포를 한 흐름으로 처리

이를 통해 ERP 커스터마이징에서 흔히 생기는 **기획 공백 · 운영 데이터 미스매치 · 배포 후 디버깅 지연**을 AI로 보완하는 방식을 체득했습니다.

---

## 핵심 역량

1. **기업 운영 프로세스 · 모듈 간 상호작용**  
   CRM·영업·구매/결재·재고·회계·자산 등 ERP 업무 흐름을 이해하고,  
   모듈 의존성(`depends`)·모델/뷰 상속·데이터 연동을 통해 기능이 서로 맞물리도록 설계 (예: `crm_opp_kanban` ↔ `crm_sales_kpi` ↔ `crm_opp_automation`)
2. **비즈니스 워크플로우 분석**  
   결재·재고 알림·자산 이동·영업 KPI 등 현업 프로세스를 코드로 모델링
3. **Odoo ORM · PostgreSQL**  
   모델 상속, Computed Field, Constraint, Related Field, SQL 관점의 데이터 설계
4. **UI / UX 커스터마이징**  
   XML View 상속, Wizard, Kanban, OWL 대시보드
5. **자동화**  
   `ir.cron`, 메일 알림, Stage/State 기반 파이프라인
6. **보안**  
   `ir.model.access`, Record Rule, Security Group
7. **협업**  
   Git 브랜치·커밋, GitLab, 모듈 단위 개발·배포 흐름
8. **AI 협업 개발**  
   GPT로 기획·워크플로우 구축 → Claude MCP로 운영 접속·데이터 기입 → Cursor로 개발·디버깅·운영 서버 반영

---

## ⚙️ 환경

- **Odoo**: 19.0
- **Python**: 3.x
- **DB**: PostgreSQL, DB Manager: DBeaver
- **Addons Path**: `custom_addons` 디렉터리를 Odoo `addons_path`에 추가

모듈별 설치 예시:

```bash
# Odoo 쉘 또는 Apps 메뉴에서 모듈 검색 후 Install / Upgrade
./odoo-bin -d <database> -i <module_name> -u <module_name>
```

---

## 👤 작성자

**CK** — Blue Stone Solutions  
Odoo ERP 커스텀 모듈 개발 · 사내 PMS · 영업 목표 관리 · 기업 운영 프로세스 분석 · Python / PostgreSQL  
AI 협업: GPT(기획) · Claude MCP(운영) · Cursor(개발·배포)

---

## 📄 라이선스

대부분의 모듈은 **LGPL-3** 라이선스를 따릅니다.



<div align="center">
  <a href="https://github.com/DamingoKim" style="text-decoration: none;">
    <img src="https://images.seeklogo.com/logo-png/30/2/github-logo-png_seeklogo-304612.png" alt="GitHub" height="28"/>
  </a>
  <a href="https://www.blue-stone.kr" style="text-decoration: none; margin-left: 12px;">
    <img src="https://www.blue-stone.kr/logo/logo.png" alt="Blue Stone Solutions" height="28"/>
  </a>
</div>
