"""사서 보고서 자동 생성 (P-024·P-028 통합·Cycle 162).

근거:
- P-024: 2026 학교도서관 진흥 시행계획 = 보고서 부담 ↑ (오마이뉴스)
- P-028: libsta·KOLASYS-NET 통계 보고 수동 = 사서 페인
- 헌법 §10 정합: AI 사실 = audit log·사용자 검수 의무 (100% 자동 X)
- 헌법 §14: 자관 데이터 X·offline·session_state·사용자 컴퓨터

원칙:
- markdown 텍스트만 (LLM 호출 X·offline)
- 사서 검수 단계 명시 (자동 결정 X)
- 외부 양식 정합 (학교도서관 시행계획·KOLAS 통계)
"""

from __future__ import annotations

from librarian_overtime.alerts import BurnoutRisk
from librarian_overtime.core import OvertimeReport


def generate_monthly_report_md(
    report: OvertimeReport,
    librarian_name: str = "(사서명)",
    library_name: str = "(도서관명)",
    month_label: str = "(YYYY-MM)",
) -> str:
    """월간 야근·번아웃 보고서 markdown 자동 생성.

    헌법 §10: 사용자 검수 단계 = 첫 줄 명시.
    헌법 §11: raw % X·카테고리 표시.
    """
    risk_emoji = {
        BurnoutRisk.GREEN: "🟢",
        BurnoutRisk.YELLOW: "🟡",
        BurnoutRisk.ORANGE: "🟠",
        BurnoutRisk.RED: "🔴",
    }
    emoji = risk_emoji.get(report.burnout_risk, "⚪")

    lines: list[str] = [
        f"# {month_label} {library_name} 사서 근무 보고서",
        "",
        "> **본인 검수 후 결재 의무** (헌법 §10·100% 자동 X)",
        "> 본 보고서 = 자기 측정 보조·**의료/심리 자문 X**",
        "",
        f"## 1. 작성자",
        f"- 사서: {librarian_name}",
        f"- 도서관: {library_name}",
        f"- 기간: {month_label}",
        "",
        "## 2. 근무 통계",
        f"- 총 근무 시간: **{report.total_work_hours} 시간**",
        f"- 총 야근 시간: **{report.total_overtime_hours} 시간**",
        f"- 주 평균 야근: **{report.weekly_avg_overtime} 시간**",
        f"- 평균 휴게: **{report.avg_break_minutes} 분/일**",
        f"- 측정 일수: **{len(report.daily_overtime_hours)} 일**",
        "",
        "## 3. 번아웃 위험도",
        f"- {emoji} **{report.burnout_risk.value}** (KOSHA 가이드라인 정합)",
        "",
        "## 4. 권고 사항",
    ]

    for rec in report.recommendations:
        lines.append(f"- {rec}")

    lines.extend([
        "",
        "## 5. 면책 사항",
        "- 본 보고서 = 자기 측정 보조·**의료/심리 자문 아님**",
        "- 증상 지속 시 = 정신건강 전문의 상담 권고 (1577-0199 24h)",
        "- 데이터 = 사용자 컴퓨터 (헌법 §14·외부 서버 저장 X)",
        "- 본인 검수 후 결재 (헌법 §10·자동 결정 X)",
        "",
        f"---",
        f"_사서_야근_추적·KOSHA·근로기준법 §53 정합·MIT·Apache-2.0_",
    ])
    return "\n".join(lines)


def generate_school_library_summary_md(
    report: OvertimeReport,
    school_name: str = "(학교명)",
    semester_label: str = "(2026-1학기)",
) -> str:
    """학교도서관 진흥 시행계획 요약 (P-024 시드·교육청 양식 base).

    범위: 야근·번아웃 통계만 (전체 진흥 계획 = 사서교사 검수 작성).
    헌법 §10: 시행 계획 본문 = 사서교사 직접 작성·본 모듈 = 통계만 보조.
    """
    lines: list[str] = [
        f"# {semester_label} {school_name} 학교도서관 사서 근무 통계 요약",
        "",
        "> 본 요약 = **사서교사 진흥 시행계획 작성 보조** (보고서 본문 X)",
        "> 본인 작성·본인 결재 의무 (헌법 §10)",
        "",
        f"## 사서 근무 통계 (요약)",
        f"- 총 근무 시간: {report.total_work_hours} h",
        f"- 총 야근 시간: {report.total_overtime_hours} h",
        f"- 주 평균 야근: {report.weekly_avg_overtime} h",
        f"- 번아웃 위험: {report.burnout_risk.value}",
        f"- 측정 일수: {len(report.daily_overtime_hours)} 일",
        "",
        f"## 정합 양식",
        f"- 학교도서관 진흥법 §13 (운영 보고)",
        f"- 시도교육청 진흥 시행계획 양식",
        f"- 본 통계 = 「운영 현황」 항목 base",
        "",
        f"## 면책",
        f"- 본 요약 = 통계 자동 집계만",
        f"- 「개선 계획·정책 제안」 = 사서교사 직접 작성",
        f"- 데이터 = 사용자 컴퓨터 한정 (헌법 §14)",
    ]
    return "\n".join(lines)


__all__ = [
    "generate_monthly_report_md",
    "generate_school_library_summary_md",
]
