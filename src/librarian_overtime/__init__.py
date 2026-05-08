"""librarian-overtime — 사서 야근 추적·번아웃 경고·월간 통계.

ADR 0053 정합·30 apps portfolio #4·founder fit (PO = 사서 = 사용자).
외부 research 정합 (감정노동 67.9%·임금 박탈감 65.2%·사서 충원율 18.2%).
헌법 §14·자관 데이터 X·offline 우선.
"""

from __future__ import annotations

from librarian_overtime.alerts import BurnoutRisk, generate_recommendations, judge_burnout_risk
from librarian_overtime.core import OvertimeReport, WorkDay, analyze, calculate_daily_overtime
from librarian_overtime.reports import (
    generate_monthly_report_md,
    generate_school_library_summary_md,
)

__version__ = "0.2.0"
__all__ = [
    "BurnoutRisk",
    "OvertimeReport",
    "WorkDay",
    "analyze",
    "calculate_daily_overtime",
    "generate_monthly_report_md",
    "generate_recommendations",
    "generate_school_library_summary_md",
    "judge_burnout_risk",
]
