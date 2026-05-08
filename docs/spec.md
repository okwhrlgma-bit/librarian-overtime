# spec.md — librarian-overtime (#4 / 30 apps)

> ADR 0053 정합·1주 1앱 사이클·founder fit·외부 research 정합
> 1줄 설명: **사서 일과 시간 → 야근율·번아웃 경고·월간 통계 (수익화 자산)**

## 0. 단일 기능 (1줄)

```
input  = list[WorkDay(date, start, end, break_minutes?, tasks?)]
output = OvertimeReport(daily_overtime, weekly_avg, monthly_trend, burnout_risk, recommendations)
```

## 1. 외부 research 정합 (Cycle 85·ADR 0054)

검증된 사서 페인 (정부·학술·언론 출처):
- **감정노동 67.9%** (사서·이용자 응대 스트레스)
- **임금 박탈감 65.2%** (정규·비정규 격차·박탈감)
- **사서 0명 학교 50곳** (학교사서 미배치)
- **사서 충원율 18.2%** (만성 미달)
- 야근·번아웃 = 사서 5 핵심 페인 중 2건
- 비정규직 사서 월급 130~160만원 (브런치 @callme112)

→ #4 = **사서 워라밸 자기 측정 도구** (B2C·자비 결제 ₩4,000~6,000원/월 한도 정합).

## 2. 평가축 (ADR 0053)

| 항목 | 값 |
|---|---|
| 단일 기능 명확성 | ✅ 1줄 |
| 버그 0 | ✅ tests ≥ 15 + ruff 0 |
| 1주 완성 | ✅ 1 cycle = spec + 코드 + tests |
| 라이선스 | ✅ MIT |
| 한국어 friendly | ✅ docs·UI 한국어·사서 호칭 |
| 자관 데이터 X | ✅ 사용자 일과 시간만·자관 .mrc X |

## 3. 알고리즘

### 야근 정의
- 표준 근무 = 9 hour (40h/week·점심 1h 제외 = 8h)
- 일일 야근 = 실 근무 - 8h (음수 = 0)
- 주간 야근 = 합 / 주
- 월간 트렌드 = 4주 이동평균

### 번아웃 위험 카테고리 (KOSHA·외부 research 정합)
- **GREEN** (안전): 주간 야근 ≤ 5h·휴게 ≥ 1h/일
- **YELLOW** (주의): 주간 야근 5~10h
- **ORANGE** (경고): 주간 야근 10~20h
- **RED** (위험): 주간 야근 > 20h·연속 4주 ↑·휴게 < 30분

### 헌법 §11 정합 (신뢰도 카테고리)
- raw % UI/CLI 표시 X
- 카테고리 (안전/주의/경고/위험) 표시
- 사서 본인 자기 판단 보존

## 4. 출력 형식

```python
@dataclass(frozen=True)
class WorkDay:
    date: str          # ISO 8601 (YYYY-MM-DD)
    start: str         # HH:MM
    end: str           # HH:MM
    break_minutes: int = 60
    tasks: tuple[str, ...] = ()

@dataclass(frozen=True)
class OvertimeReport:
    daily_overtime_hours: dict[str, float]  # {date: hours}
    weekly_avg_overtime: float
    monthly_trend: list[float]  # 4주 이동평균
    burnout_risk: BurnoutRisk   # GREEN·YELLOW·ORANGE·RED
    recommendations: list[str]   # 사서 친화 조언 (한국어)
    total_overtime_hours: float
```

## 5. 의존성

- Python 3.11+ (StrEnum)
- pytest (dev)
- ruff (dev)
- **외부 API X** (헌법 §14·offline 우선)

## 6. 수익화 가설 (PO 결정 시 활성)

- B2C 사서 자비 결제 ₩4,900/월 (외부 research·자비 한도 정합)
- founder fit: PO = 사서 = "야근 추적이 필요했음" 자기 검증
- 페르소나 정합: γ 사서교사 (학교운영비)·α 재단 위탁 (법인카드 X·B2C)
- 발사 = ADR 0052 정합 = 보류

## 7. 완성 조건 (이 cycle)

- [x] spec.md
- [x] LICENSE (MIT)
- [x] pyproject.toml
- [x] src/librarian_overtime/{__init__·core·alerts·cli}.py
- [x] tests/test_core.py ≥ 15
- [x] README.md (한국어·1 페이지)

## 8. 다음 cycle 계획

- Streamlit UI (사서 친화·KWCAG 2.2 AA)
- 월간 PDF 보고서 자동 (matplotlib)
- ical 캘린더 import (구글 캘린더 sync)
- 동료 비교 (anonymous·옵트인)
