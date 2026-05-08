"""librarian-overtime core 테스트 (≥15)."""

from __future__ import annotations

import pytest

from librarian_overtime.alerts import BurnoutRisk, generate_recommendations, judge_burnout_risk
from librarian_overtime.core import WorkDay, analyze, calculate_daily_overtime


class TestWorkDay:
    def test_minimal_construction(self) -> None:
        d = WorkDay(date="2026-05-08", start="09:00", end="18:00")
        assert d.date == "2026-05-08"
        assert d.break_minutes == 60

    def test_date_required(self) -> None:
        with pytest.raises(ValueError, match="date는 필수"):
            WorkDay(date="", start="09:00", end="18:00")

    def test_invalid_time_format(self) -> None:
        with pytest.raises(ValueError, match=r"start은 HH:MM"):
            WorkDay(date="2026-05-08", start="9am", end="18:00")

    def test_negative_break_rejected(self) -> None:
        with pytest.raises(ValueError, match=r"break_minutes는 음수 불가"):
            WorkDay(date="2026-05-08", start="09:00", end="18:00", break_minutes=-10)

    def test_immutable_frozen(self) -> None:
        from dataclasses import FrozenInstanceError

        d = WorkDay(date="2026-05-08", start="09:00", end="18:00")
        with pytest.raises(FrozenInstanceError):
            d.date = "2026-05-09"  # type: ignore[misc]


class TestDailyOvertime:
    def test_no_overtime_8h(self) -> None:
        # 09:00~18:00 break 60 = 8h 정확
        d = WorkDay(date="2026-05-08", start="09:00", end="18:00", break_minutes=60)
        assert calculate_daily_overtime(d) == 0.0

    def test_2h_overtime(self) -> None:
        # 09:00~20:00 break 60 = 10h = 2h 야근
        d = WorkDay(date="2026-05-08", start="09:00", end="20:00", break_minutes=60)
        assert calculate_daily_overtime(d) == 2.0

    def test_short_workday_not_negative(self) -> None:
        # 09:00~14:00 break 60 = 4h = 음수 = 0
        d = WorkDay(date="2026-05-08", start="09:00", end="14:00", break_minutes=60)
        assert calculate_daily_overtime(d) == 0.0

    def test_overnight_shift(self) -> None:
        # 18:00~02:00 다음날·break 60 = 7h = 0 (자정 넘김 처리)
        d = WorkDay(date="2026-05-08", start="18:00", end="02:00", break_minutes=60)
        assert calculate_daily_overtime(d) == 0.0

    def test_overnight_with_overtime(self) -> None:
        # 18:00~05:00 break 60 = 10h = 2h 야근
        d = WorkDay(date="2026-05-08", start="18:00", end="05:00", break_minutes=60)
        assert calculate_daily_overtime(d) == 2.0


class TestBurnoutRisk:
    def test_green_low_overtime(self) -> None:
        assert judge_burnout_risk(weekly_avg_overtime=2.0) == BurnoutRisk.GREEN

    def test_yellow_5_to_10(self) -> None:
        assert judge_burnout_risk(weekly_avg_overtime=7.0) == BurnoutRisk.YELLOW

    def test_orange_10_to_20(self) -> None:
        assert judge_burnout_risk(weekly_avg_overtime=15.0) == BurnoutRisk.ORANGE

    def test_red_above_20(self) -> None:
        assert judge_burnout_risk(weekly_avg_overtime=25.0) == BurnoutRisk.RED

    def test_red_consecutive_4_weeks(self) -> None:
        # 야근 8h (YELLOW)·but 4주 연속 10h+ = RED
        assert judge_burnout_risk(weekly_avg_overtime=8.0, consecutive_high_weeks=4) == BurnoutRisk.RED

    def test_red_short_break_with_overtime(self) -> None:
        # 휴게 < 30분 + 야근 5h+ = RED
        assert judge_burnout_risk(weekly_avg_overtime=8.0, avg_break_minutes=20) == BurnoutRisk.RED

    def test_negative_overtime_treated_as_zero(self) -> None:
        # 음수 = GREEN (이른 퇴근)
        assert judge_burnout_risk(weekly_avg_overtime=-2.0) == BurnoutRisk.GREEN


class TestRecommendations:
    def test_green_positive_message(self) -> None:
        recs = generate_recommendations(BurnoutRisk.GREEN, 2.0, 60)
        assert len(recs) >= 2
        assert any("워라밸" in r for r in recs)

    def test_red_emergency_resources(self) -> None:
        recs = generate_recommendations(BurnoutRisk.RED, 25.0, 60)
        assert any("1577-0199" in r or "1393" in r for r in recs)
        assert any("위험" in r for r in recs)

    def test_short_break_warning(self) -> None:
        recs = generate_recommendations(BurnoutRisk.YELLOW, 7.0, 20)
        assert any("휴게" in r and "근로기준법" in r for r in recs)

    def test_disclaimer_always_present(self) -> None:
        for risk in BurnoutRisk:
            recs = generate_recommendations(risk, 5.0, 60)
            assert any("자기 측정" in r and "의료" in r for r in recs)


class TestAnalyze:
    def test_empty_input_rejected(self) -> None:
        with pytest.raises(ValueError, match="최소 1일"):
            analyze([])

    def test_single_workday(self) -> None:
        days = [WorkDay(date="2026-05-08", start="09:00", end="20:00")]
        report = analyze(days)
        assert report.total_overtime_hours == 2.0
        assert report.burnout_risk == BurnoutRisk.GREEN  # 1일 = 주간 환산 2h

    def test_full_week_high_overtime(self) -> None:
        # 09:00~21:00 break 60 = 11h = 3h 야근·5일 = 15h 주간 → ORANGE 또는 RED
        days = [
            WorkDay(date=f"2026-05-{i:02d}", start="09:00", end="21:00", break_minutes=60)
            for i in range(4, 9)
        ]
        report = analyze(days)
        assert report.total_overtime_hours == 15.0
        assert report.burnout_risk in {BurnoutRisk.ORANGE, BurnoutRisk.RED}

    def test_recommendations_always_returned(self) -> None:
        days = [WorkDay(date="2026-05-08", start="09:00", end="18:00")]
        report = analyze(days)
        assert len(report.recommendations) >= 2

    def test_avg_break_minutes_calculated(self) -> None:
        days = [
            WorkDay(date="2026-05-08", start="09:00", end="18:00", break_minutes=60),
            WorkDay(date="2026-05-09", start="09:00", end="18:00", break_minutes=30),
        ]
        report = analyze(days)
        assert report.avg_break_minutes == 45.0


class TestPrivacyAndConstitution:
    def test_no_external_data_leak(self) -> None:
        # 분석은 입력 외 어떤 외부 자원도 변경 X
        days = [WorkDay(date="2026-05-08", start="09:00", end="18:00")]
        report1 = analyze(days)
        report2 = analyze(days)
        # 동일 입력 = 동일 출력 (헌법 §9 정합)
        assert report1.weekly_avg_overtime == report2.weekly_avg_overtime
        assert report1.burnout_risk == report2.burnout_risk

    def test_input_immutable_after_analyze(self) -> None:
        days = [WorkDay(date="2026-05-08", start="09:00", end="18:00")]
        original_date = days[0].date
        analyze(days)
        assert days[0].date == original_date

    def test_no_raw_percentage_exposed(self) -> None:
        # 헌법 §11 정합·BurnoutRisk = 카테고리·raw % X
        days = [WorkDay(date="2026-05-08", start="09:00", end="22:00")]
        report = analyze(days)
        assert isinstance(report.burnout_risk, BurnoutRisk)
        assert report.burnout_risk.value in {"안전", "주의", "경고", "위험"}
