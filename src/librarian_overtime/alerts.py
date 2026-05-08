"""번아웃 위험 판정 + 사서 친화 권고 생성 (KOSHA + 외부 research 정합).

원칙 (헌법 §11 정합):
- raw % 표시 X·카테고리 (GREEN·YELLOW·ORANGE·RED) 표시
- 사서 본인 자기 판단 보존 (자동 결정 X)
- 사서 호칭·한국어 권고
"""

from __future__ import annotations

from enum import StrEnum


class BurnoutRisk(StrEnum):
    """번아웃 위험 4단계 (KOSHA 가이드라인 정합)."""

    GREEN = "안전"
    YELLOW = "주의"
    ORANGE = "경고"
    RED = "위험"


# 임계값 (주간 야근 시간)
WEEKLY_OVERTIME_GREEN_MAX = 5.0  # ≤ 5h = 안전
WEEKLY_OVERTIME_YELLOW_MAX = 10.0  # 5~10h = 주의
WEEKLY_OVERTIME_ORANGE_MAX = 20.0  # 10~20h = 경고
# > 20h = RED 위험


def judge_burnout_risk(
    weekly_avg_overtime: float,
    consecutive_high_weeks: int = 0,
    avg_break_minutes: float = 60.0,
) -> BurnoutRisk:
    """번아웃 위험 판정.

    Args:
        weekly_avg_overtime: 주간 평균 야근 시간 (음수 허용·0 처리)
        consecutive_high_weeks: 주간 야근 10h+ 연속 주 수
        avg_break_minutes: 일평균 휴게 시간 (분)

    Returns:
        BurnoutRisk 카테고리
    """
    overtime = max(0.0, weekly_avg_overtime)

    # RED: 위험 (즉시 휴식 권고)
    if overtime > WEEKLY_OVERTIME_ORANGE_MAX:
        return BurnoutRisk.RED
    if consecutive_high_weeks >= 4:
        return BurnoutRisk.RED
    if avg_break_minutes < 30 and overtime > WEEKLY_OVERTIME_GREEN_MAX:
        return BurnoutRisk.RED

    # ORANGE: 경고
    if overtime > WEEKLY_OVERTIME_YELLOW_MAX:
        return BurnoutRisk.ORANGE

    # YELLOW: 주의
    if overtime > WEEKLY_OVERTIME_GREEN_MAX:
        return BurnoutRisk.YELLOW

    return BurnoutRisk.GREEN


def generate_recommendations(
    risk: BurnoutRisk,
    weekly_avg_overtime: float,
    avg_break_minutes: float = 60.0,
) -> list[str]:
    """사서 친화 권고 생성 (한국어·헌법 §12 사서 호칭 정합).

    원칙:
    - 사서 호칭 ("선생님" 또는 "사서님")
    - 명령형 X·제안형
    - 외부 research 사실 인용 (사서 67.9% 감정노동·65.2% 임금 박탈)
    """
    recommendations: list[str] = []

    if risk == BurnoutRisk.GREEN:
        recommendations.append("✅ 사서님, 워라밸 잘 유지하고 계십니다. 이대로 유지해 주세요.")
        recommendations.append("📚 자기 발전 시간을 확보하기 좋은 시점입니다.")
    elif risk == BurnoutRisk.YELLOW:
        recommendations.append(
            f"⚠️ 주간 야근 {weekly_avg_overtime:.1f}시간·주의 단계입니다. "
            "한 주 1회는 정시 퇴근을 권장합니다."
        )
        recommendations.append("💼 일과 분배 검토·관장님과 상의 권고.")
    elif risk == BurnoutRisk.ORANGE:
        recommendations.append(
            f"🔶 주간 야근 {weekly_avg_overtime:.1f}시간·경고 단계입니다. "
            "사서 67.9%가 감정노동을 호소합니다."
        )
        recommendations.append("⏰ 야근 원인 (수서·정리·이용자 응대) 분석 권고.")
        recommendations.append("🤝 관장·동료와 업무 재배분 논의 시점.")
    elif risk == BurnoutRisk.RED:
        recommendations.append(
            f"🚨 주간 야근 {weekly_avg_overtime:.1f}시간·위험 단계입니다. "
            "즉시 휴식·관장 보고가 필요합니다."
        )
        recommendations.append("🆘 청년 마음건강 (1577-0199) 또는 1393 상담 가능합니다.")
        recommendations.append("📋 노동부 신고도 검토 가치가 있습니다 (52시간제 위반 시).")

    if avg_break_minutes < 30:
        recommendations.append(
            f"☕ 일평균 휴게 {avg_break_minutes:.0f}분·법정 1시간 미달입니다. "
            "근로기준법 §54 정합 점검 권고."
        )

    recommendations.append("※ 본 도구는 자기 측정 보조이며 의료·법률 자문이 아닙니다.")

    return recommendations
