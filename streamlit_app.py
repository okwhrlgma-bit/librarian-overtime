"""사서 야근 추적기 Streamlit UI — 사서 본인용·번아웃 사전 인지.

ADR 0053 30 apps #4·founder fit (PO = 사서)·MAYBE 71 (글로벌 확장 시 GO).
헌법 §14 (offline·session_state)·§11 (카테고리)·§12 (KWCAG).
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))
# Cycle 171 분리·local sub-package·외부 GitHub repo 정합
sys.path.insert(0, str(Path(__file__).parent / "_shared"))

import streamlit as st  # type: ignore[import-not-found]

from librarian_overtime import (
    WorkDay,
    analyze,
    generate_monthly_report_md,
    generate_school_library_summary_md,
)

try:
    from landing.streamlit_helper import (
        render_cta_bar,
        render_disclaimer_footer,
        render_features_comparison,
        render_founder_story,
        render_onboarding_bar,
        render_persona_match,
        render_pricing_grid,
    )

    SHARED_LANDING_AVAILABLE = True
except ImportError:
    SHARED_LANDING_AVAILABLE = False

try:
    from onboarding import calculate_founding_slot, get_current_milestone

    SHARED_ONBOARDING_AVAILABLE = True
except ImportError:
    SHARED_ONBOARDING_AVAILABLE = False

st.set_page_config(
    page_title="사서 야근 추적기 — 번아웃 사전 인지·offline·MIT",
    page_icon="🌙",
    layout="centered",
)

st.markdown(
    """
    # 🌙 사서 야근 추적기

    **일과 입력 → 주간 야근·번아웃 위험·권고 자동·offline**

    > 사서 감정노동 67.9%·임금 박탈감 65.2%·충원율 18.2% (외부 research 정합)
    > 데이터 = 사용자 컴퓨터·외부 서버 X (헌법 §14)
    """
)

st.divider()

if SHARED_LANDING_AVAILABLE:
    with st.expander("💰 가격·시작하기 (펼치기)"):
        if SHARED_ONBOARDING_AVAILABLE:
            slot = calculate_founding_slot(taken=0, discount_percent=50)
            milestone = get_current_milestone(0)
            render_onboarding_bar(slot.label_kr, milestone.label_kr)
        if render_cta_bar(
            "🚀 14일 무료 체험 시작",
            sublabel="가입 X·즉시 사용·결제 = PO 결정 시 활성",
        ):
            st.info("✅ 가입 폼 = PO 외부 작업 1시간 후 활성")
        render_pricing_grid([
            {"name": "Free", "price_krw": 0, "features": ["7일 추적", "기본 그래프", "MIT 무료"], "cta": "무료"},
            {
                "name": "Pro",
                "price_krw": 4_900,
                "features": ["무제한 추적", "월간 PDF 리포트", "번아웃 알림"],
                "recommended": True,
                "cta": "Pro 14일 무료",
            },
            {
                "name": "Founding 50%",
                "price_krw": 2_450,
                "features": ["Pro 영구 50%", "100명 한정"],
                "cta": "Founding",
            },
        ])
        render_features_comparison([
            {"기능": "데이터 위치", "우리": "사용자 컴퓨터 (헌법 §14)", "Toggl": "서버"},
            {"기능": "사서 특화", "우리": "✅ (감정노동·KOSHA)", "Toggl": "❌"},
            {"기능": "라이선스", "우리": "MIT (오픈)", "Toggl": "비공개"},
        ])

if "workdays" not in st.session_state:
    st.session_state.workdays = []

with st.form("add_workday"):
    st.subheader("📅 일과 추가")
    col1, col2, col3 = st.columns(3)
    with col1:
        date_input = st.date_input("날짜")
    with col2:
        start = st.text_input("출근 (HH:MM)", value="09:00")
        end = st.text_input("퇴근 (HH:MM)", value="18:00")
    with col3:
        break_min = st.number_input("휴게 (분)", min_value=0, value=60, step=10)
    submitted = st.form_submit_button("✅ 추가", type="primary")

if submitted:
    try:
        wd = WorkDay(
            date=date_input.isoformat(),
            start=start,
            end=end,
            break_minutes=int(break_min),
        )
        st.session_state.workdays.append(wd)
        st.success(f"✅ 추가: {wd.date} {wd.start}~{wd.end}")
    except ValueError as e:
        st.error(f"입력 오류: {e}")

st.divider()

if st.session_state.workdays:
    st.subheader(f"📊 분석 ({len(st.session_state.workdays)}일)")
    report = analyze(st.session_state.workdays)
    col1, col2, col3 = st.columns(3)
    col1.metric("총 야근", f"{report.total_overtime_hours}h")
    col2.metric("주 평균 야근", f"{report.weekly_avg_overtime}h")
    col3.metric("번아웃 위험", report.burnout_risk.value)

    if report.burnout_risk.value in {"높음", "매우 높음"}:
        st.error("🚨 번아웃 사전 신호·휴가·면담 권고")
    elif report.burnout_risk.value == "보통":
        st.warning("⚠ 야근 누적 모니터")
    else:
        st.success("✅ 정상 범위")

    st.subheader("📝 권고")
    for rec in report.recommendations:
        st.markdown(f"- {rec}")

    # 보고서 자동 생성 (Cycle 162 신규·P-024·P-028 시드)
    st.subheader("📄 보고서 자동 생성")
    st.caption("**본인 검수 후 결재 의무** (헌법 §10·100% 자동 X)")

    col_a, col_b = st.columns(2)
    with col_a:
        librarian_name = st.text_input("사서명", value="(사서명)")
        library_name = st.text_input("도서관명", value="(도서관명)")
        month_label = st.text_input("기간", value="2026-05")
        if st.button("📄 월간 보고서 markdown 생성", type="primary"):
            md = generate_monthly_report_md(
                report,
                librarian_name=librarian_name,
                library_name=library_name,
                month_label=month_label,
            )
            st.code(md, language="markdown")
            st.download_button(
                "💾 markdown 다운로드",
                data=md,
                file_name=f"{month_label}_{library_name}_사서_근무보고서.md",
                mime="text/markdown",
            )

    with col_b:
        school_name = st.text_input("학교명", value="(학교명)")
        semester_label = st.text_input("학기", value="2026-1학기")
        if st.button("🏫 학교도서관 시행계획 요약 markdown"):
            md = generate_school_library_summary_md(
                report,
                school_name=school_name,
                semester_label=semester_label,
            )
            st.code(md, language="markdown")
            st.download_button(
                "💾 시행계획 요약 다운로드",
                data=md,
                file_name=f"{semester_label}_{school_name}_사서근무_요약.md",
                mime="text/markdown",
            )

    if st.button("🗑️ 초기화"):
        st.session_state.workdays = []
        st.rerun()
else:
    st.info("📅 위 폼에서 일과를 추가하면 야근 분석이 시작됩니다.")

st.divider()

if SHARED_LANDING_AVAILABLE:
    render_persona_match([
        {
            "title_ko": "🌙 1인 사서 (Tier 1·PO 정합)",
            "description_ko": "공공·학교·작은도서관 1인 운영·매일 21:00~ 야근·번아웃 사전 인지",
            "fit_score": "✅ founder fit·B2C 사서 본인 결제",
        },
        {
            "title_ko": "👨‍💼 1인 사무직 (확장)",
            "description_ko": "감정노동·고정 근무·휴가 X·번아웃 위험",
            "fit_score": "🟡 글로벌 확장 시 GO",
        },
    ])
    render_founder_story(
        "사서 출신 1인 PO 조기흠 본인 야근 = 21:00 기본·"
        "감정노동 67.9% (정부 research)·KOSHA 번아웃 정합·MIT·offline."
    )
    render_disclaimer_footer(
        github_url="https://github.com/okwhrlgma-bit/library",
        contact_email="okwhrlgma@gmail.com",
    )

st.caption(
    """
    **🔒 데이터 = 사용자 컴퓨터** (헌법 §14·offline·session_state)
    **🆓 MIT**·**📌 면책**: 자기 측정·의료/심리 자문 X·**📜 7일 환불**
    **데이터 정합**: 감정노동 67.9%·임금 박탈감 65.2%·충원율 18.2%·KOSHA
    """
)
