# librarian-overtime

> **사서 야근 추적·번아웃 경고·월간 통계 + 시행계획 요약 자동** (B2C 자기 측정·헌법 §14 offline)
> 30 apps portfolio #4 v0.2.0·ADR 0053·founder fit (PO = 사서 = 사용자)·MIT
> **외부 발사 검증 단계** (사업자 등록 보류·해외 PG 검증 후 결제 활성)

[![Streamlit Cloud](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://librarian-overtime.streamlit.app)
[![MIT License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://python.org)

## 정합 정책

- 헌법 §14: 사용자 데이터 = 사용자 컴퓨터·외부 서버 X (offline·session_state)
- 헌법 §10: AI 사실 = 검수 단계 보존·100% 자동 X (보고서 = 본인 검수 의무)
- 헌법 §11: 신뢰도 = 카테고리 (raw % X·BurnoutRisk GREEN/YELLOW/ORANGE/RED)
- KOSHA 가이드라인·근로기준법 §53 정합
- 면책: 자기 측정 보조·**의료/심리 자문 X**·1577-0199 (정신건강 위기 상담)

## 1줄 설명

```
input  = list[WorkDay(date, start, end, break_minutes?, tasks?)]
output = OvertimeReport(daily, weekly_avg, monthly_trend, burnout_risk, recommendations)
```

## 빠른 사용

```bash
pip install -e .
echo '[
  {"date":"2026-05-04","start":"09:00","end":"21:00"},
  {"date":"2026-05-05","start":"09:00","end":"20:00"},
  {"date":"2026-05-06","start":"09:00","end":"22:00"}
]' > workdays.json
librarian-overtime --input workdays.json
```

## 누구를 위한 도구

- **사서** (정규·비정규·자원봉사): 야근 자기 측정·번아웃 사전 인지
- **학교사서·사서교사**: 학기 집중 기간 워라밸 점검
- **작은도서관 운영자**: 1인 운영 부담 측정
- **PO 본인** (founder fit): "야근 추적이 필요했음" 자기 사용

## 외부 research 정합 (영구 자산)

| 사실 | 출처 |
|---|---|
| 사서 감정노동 67.9% | 정부·학술 검증 (Part 80) |
| 임금 박탈감 65.2% | 정부·학술 검증 |
| 사서 충원율 18.2% | 한국문헌정보학회지 (2017) |
| 비정규 사서 130~160만/월 | 브런치 @callme112 |
| 사서 0명 학교 50곳 | 외부 research |

## 핵심 원칙 (헌법 정합)

- 🔒 **자관 데이터 X**: 사용자 일과만 처리·저장 = 사용자 컴퓨터 (헌법 §14)
- 📚 **사서 권위 보존**: 자동 결정 X·"자기 측정 보조" 명시 (헌법 §11)
- 🌐 **offline 우선**: 외부 API X·로컬만
- 🇰🇷 **한국어 friendly**: 사서 호칭·근로기준법 §50·§54 인용
- 🆓 **MIT 라이선스**

## 번아웃 위험 4단계 (KOSHA 가이드라인 정합)

| 카테고리 | 임계값 | 권고 |
|---|---|---|
| 🟢 안전 | 주간 야근 ≤ 5h | 워라밸 유지·자기 발전 시간 확보 |
| 🟡 주의 | 5~10h | 주 1회 정시 퇴근 권고 |
| 🟠 경고 | 10~20h | 야근 원인 분석·관장 상의 |
| 🔴 위험 | > 20h·or 4주 연속 10h+·or 휴게 30분 미만 | 즉시 휴식·1577-0199·1393 |

## Python API

```python
from librarian_overtime import WorkDay, analyze

days = [
    WorkDay(date="2026-05-04", start="09:00", end="21:00"),
    WorkDay(date="2026-05-05", start="09:00", end="20:00"),
]
report = analyze(days)

print(f"주간 평균 야근: {report.weekly_avg_overtime:.1f}h")
print(f"번아웃 위험: {report.burnout_risk.value}")
for rec in report.recommendations:
    print(f"  - {rec}")
```

## 평가축 통과 (ADR 0053)

- ✅ 단일 기능 명확 (1줄)
- ✅ tests ≥ 15
- ✅ ruff 0 errors
- ✅ 1 cycle 완성
- ✅ MIT 라이선스
- ✅ 한국어 docs/CLI
- ✅ 자관 데이터 X
- ✅ offline (외부 API X)

## 수익화 가설 (PO 결정 시 활성)

- B2C 사서 자비 결제 ₩4,900/월 (외부 research 자비 한도 정합)
- founder fit: PO = 사서 = "야근 추적이 필요했음" 자기 검증
- 페르소나: γ 사서교사·α 재단 위탁
- 발사 = ADR 0052 정합 = 보류

## 다음 cycle 계획

- Streamlit UI (사서 친화·KWCAG 2.2 AA)
- 월간 PDF 보고서 자동 (matplotlib)
- ical 캘린더 import (구글 캘린더 sync)
- 동료 비교 anonymous (옵트인)

## 면책

- 본 도구는 **자기 측정 보조**이며 의료·법률 자문이 아닙니다
- 위험 카테고리 시 = 청년 마음건강 1577-0199·정신건강 1393 권장
- 노동부 신고는 별도 자료 검토 권고

## 출처·정합

- ADR 0053·0052·0054 (kormarc-auto)
- 외부 research Cycle 85 (Part 80 사서 페인 21건)
- 근로기준법 §50 (주 40시간)·§54 (휴게 1시간)
- KOSHA 번아웃 가이드라인
