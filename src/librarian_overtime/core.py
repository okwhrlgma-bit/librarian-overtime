"""사서 야근 추적 핵심 로직 — WorkDay → OvertimeReport.

평가축 (ADR 0053):
- 단일 기능 = "일과 시간 → 야근율 + 번아웃 경고 + 권고"
- 자관 데이터 X (헌법 §14·사용자 일과만 처리)
- offline 우선 (외부 API X)
"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field

from librarian_overtime.alerts import BurnoutRisk, generate_recommendations, judge_burnout_risk

# 표준 근무 시간 (한국 근로기준법 §50)
STANDARD_WORK_HOURS_PER_DAY = 8.0
STANDARD_WORK_DAYS_PER_WEEK = 5


@dataclass(frozen=True)
class WorkDay:
    """일과 입력 (단일 기능 input element)."""

    date: str  # ISO 8601 YYYY-MM-DD
    start: str  # HH:MM
    end: str  # HH:MM
    break_minutes: int = 60
    tasks: tuple[str, ...] = field(default_factory=tuple)

    def __post_init__(self) -> None:
        if not self.date:
            raise ValueError("date는 필수입니다 (YYYY-MM-DD 형식)")
        _validate_time(self.start, "start")
        _validate_time(self.end, "end")
        if self.break_minutes < 0:
            raise ValueError(f"break_minutes는 음수 불가 (받음: {self.break_minutes})")


@dataclass(frozen=True)
class OvertimeReport:
    """야근 분석 결과 (단일 기능 output)."""

    daily_overtime_hours: dict[str, float]  # {date: hours}
    weekly_avg_overtime: float
    monthly_trend: list[float]  # 4주 이동평균
    burnout_risk: BurnoutRisk
    recommendations: list[str]
    total_overtime_hours: float
    total_work_hours: float
    avg_break_minutes: float


def _validate_time(time_str: str, field_name: str) -> None:
    """HH:MM 형식 검증."""
    if not time_str or ":" not in time_str:
        raise ValueError(f"{field_name}은 HH:MM 형식이어야 합니다 (받음: {time_str!r})")
    parts = time_str.split(":")
    if len(parts) != 2:
        raise ValueError(f"{field_name}은 HH:MM 형식이어야 합니다 (받음: {time_str!r})")
    try:
        hh, mm = int(parts[0]), int(parts[1])
    except ValueError as e:
        raise ValueError(f"{field_name}은 정수 시·분이어야 합니다 (받음: {time_str!r})") from e
    if not (0 <= hh <= 23 and 0 <= mm <= 59):
        raise ValueError(f"{field_name}은 00:00~23:59 범위 (받음: {time_str!r})")


def _time_to_minutes(time_str: str) -> int:
    """HH:MM → 분 단위 정수."""
    hh, mm = time_str.split(":")
    return int(hh) * 60 + int(mm)


def calculate_daily_overtime(day: WorkDay) -> float:
    """1일 야근 시간 계산 (시간 단위·소수점 허용·음수 = 0)."""
    start_min = _time_to_minutes(day.start)
    end_min = _time_to_minutes(day.end)

    # 자정 넘김 (예: 09:00 ~ 02:00 다음날)
    if end_min < start_min:
        end_min += 24 * 60

    work_minutes = end_min - start_min - day.break_minutes
    work_hours = work_minutes / 60.0
    overtime = work_hours - STANDARD_WORK_HOURS_PER_DAY
    return round(max(0.0, overtime), 2)


def _calculate_total_work_hours(day: WorkDay) -> float:
    """1일 실 근무 시간 (휴게 제외·시간 단위)."""
    start_min = _time_to_minutes(day.start)
    end_min = _time_to_minutes(day.end)
    if end_min < start_min:
        end_min += 24 * 60
    return round((end_min - start_min - day.break_minutes) / 60.0, 2)


def _group_by_week(daily: dict[str, float]) -> list[float]:
    """일별 야근 → 주간 합 (ISO 주 단위·간단·날짜 정렬 기준 7일 묶음)."""
    if not daily:
        return []
    sorted_dates = sorted(daily.keys())
    weeks: list[float] = []
    current_week: list[float] = []
    for i, date in enumerate(sorted_dates):
        current_week.append(daily[date])
        if (i + 1) % 7 == 0:
            weeks.append(round(sum(current_week), 2))
            current_week = []
    if current_week:
        weeks.append(round(sum(current_week), 2))
    return weeks


def _moving_average(weeks: list[float], window: int = 4) -> list[float]:
    """4주 이동평균."""
    if not weeks:
        return []
    if len(weeks) < window:
        return [round(sum(weeks) / len(weeks), 2)]
    result: list[float] = []
    for i in range(len(weeks) - window + 1):
        avg = sum(weeks[i : i + window]) / window
        result.append(round(avg, 2))
    return result


def _count_consecutive_high_weeks(weeks: list[float], threshold: float = 10.0) -> int:
    """주간 야근 임계값 이상 연속 주 수 (마지막부터 카운트)."""
    count = 0
    for w in reversed(weeks):
        if w >= threshold:
            count += 1
        else:
            break
    return count


def analyze(workdays: list[WorkDay]) -> OvertimeReport:
    """일과 list → OvertimeReport.

    Args:
        workdays: 일과 list (1일 이상)

    Returns:
        OvertimeReport (전 주차·번아웃·권고 포함)
    """
    if not workdays:
        raise ValueError("workdays는 최소 1일 이상 필요합니다")

    daily_overtime: dict[str, float] = {}
    daily_work: dict[str, float] = defaultdict(float)
    breaks: list[int] = []

    for day in workdays:
        daily_overtime[day.date] = calculate_daily_overtime(day)
        daily_work[day.date] = _calculate_total_work_hours(day)
        breaks.append(day.break_minutes)

    weekly_sums = _group_by_week(daily_overtime)
    weekly_avg = round(sum(weekly_sums) / len(weekly_sums), 2) if weekly_sums else 0.0
    monthly_trend = _moving_average(weekly_sums, window=4)
    consecutive_high = _count_consecutive_high_weeks(weekly_sums)
    avg_break = round(sum(breaks) / len(breaks), 1) if breaks else 60.0
    total_overtime = round(sum(daily_overtime.values()), 2)
    total_work = round(sum(daily_work.values()), 2)

    risk = judge_burnout_risk(weekly_avg, consecutive_high, avg_break)
    recommendations = generate_recommendations(risk, weekly_avg, avg_break)

    return OvertimeReport(
        daily_overtime_hours=dict(daily_overtime),
        weekly_avg_overtime=weekly_avg,
        monthly_trend=monthly_trend,
        burnout_risk=risk,
        recommendations=recommendations,
        total_overtime_hours=total_overtime,
        total_work_hours=total_work,
        avg_break_minutes=avg_break,
    )
