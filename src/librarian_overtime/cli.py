"""librarian-overtime CLI — 사서 야근 추적기."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from librarian_overtime import __version__
from librarian_overtime.core import WorkDay, analyze


def _parse_input_file(path: Path) -> list[WorkDay]:
    """JSON 파일 → WorkDay list.

    형식 예시:
    [
      {"date": "2026-05-01", "start": "09:00", "end": "20:00", "break_minutes": 60},
      {"date": "2026-05-02", "start": "09:00", "end": "18:00"}
    ]
    """
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, list):
        raise ValueError("입력 파일은 일과 list여야 합니다")
    return [
        WorkDay(
            date=item["date"],
            start=item["start"],
            end=item["end"],
            break_minutes=item.get("break_minutes", 60),
            tasks=tuple(item.get("tasks", ())),
        )
        for item in data
    ]


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(
        prog="librarian-overtime",
        description="사서 야근 추적·번아웃 경고·월간 통계 (자기 측정·헌법 §14 offline)",
    )
    parser.add_argument("--input", type=Path, required=True, help="JSON 일과 파일")
    parser.add_argument("--json", action="store_true", help="JSON 출력")
    parser.add_argument("--version", action="version", version=f"librarian-overtime {__version__}")

    args = parser.parse_args(argv)

    try:
        workdays = _parse_input_file(args.input)
    except (FileNotFoundError, ValueError, KeyError) as e:
        print(f"입력 오류: {e}", file=sys.stderr)
        return 1

    report = analyze(workdays)

    if args.json:
        result = {
            "weekly_avg_overtime_hours": report.weekly_avg_overtime,
            "total_overtime_hours": report.total_overtime_hours,
            "total_work_hours": report.total_work_hours,
            "burnout_risk": report.burnout_risk.value,
            "monthly_trend": report.monthly_trend,
            "daily_overtime": report.daily_overtime_hours,
            "recommendations": report.recommendations,
        }
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"\n📊 사서 야근 추적 보고서 (총 {len(workdays)}일)\n")
        print(f"  총 근무: {report.total_work_hours:.1f}시간")
        print(f"  총 야근: {report.total_overtime_hours:.1f}시간")
        print(f"  주간 평균 야근: {report.weekly_avg_overtime:.1f}시간")
        print(f"  일평균 휴게: {report.avg_break_minutes:.0f}분")
        print(f"\n  🚦 번아웃 위험 카테고리: {report.burnout_risk.value}\n")
        if report.monthly_trend:
            trend_str = " → ".join(f"{v:.1f}h" for v in report.monthly_trend)
            print(f"  월간 트렌드 (4주 이동평균): {trend_str}\n")
        print("  📝 권고:")
        for rec in report.recommendations:
            print(f"    {rec}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
