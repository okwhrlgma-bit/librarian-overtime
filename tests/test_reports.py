"""reports.py tests (Cycle 162·P-024·P-028 시드)."""

from __future__ import annotations

import pytest

from librarian_overtime import (
    WorkDay,
    analyze,
    generate_monthly_report_md,
    generate_school_library_summary_md,
)


@pytest.fixture
def sample_report():
    workdays = [
        WorkDay(
            date=f"2026-05-{i:02d}",
            start="09:00",
            end="20:00",
            break_minutes=60,
        )
        for i in range(1, 8)
    ]
    return analyze(workdays)


class TestGenerateMonthlyReportMd:
    def test_basic_structure(self, sample_report):
        md = generate_monthly_report_md(
            sample_report,
            librarian_name="홍길동",
            library_name="서울도서관",
            month_label="2026-05",
        )
        assert "# 2026-05 서울도서관 사서 근무 보고서" in md
        assert "홍길동" in md
        assert "서울도서관" in md

    def test_constitution_section_10(self, sample_report):
        md = generate_monthly_report_md(sample_report)
        # 헌법 §10 = 검수 의무 명시
        assert "본인 검수" in md
        assert "100% 자동 X" in md
        assert "의료/심리 자문" in md  # 면책

    def test_kosha_compliance(self, sample_report):
        md = generate_monthly_report_md(sample_report)
        assert "KOSHA" in md

    def test_constitution_section_14(self, sample_report):
        md = generate_monthly_report_md(sample_report)
        assert "헌법 §14" in md
        assert "외부 서버 저장 X" in md

    def test_burnout_risk_label(self, sample_report):
        md = generate_monthly_report_md(sample_report)
        # 4 위험 라벨 중 하나
        assert any(label in md for label in ["안전", "주의", "경고", "위험"])

    def test_emergency_hotline_included(self, sample_report):
        md = generate_monthly_report_md(sample_report)
        assert "1577-0199" in md  # 정신건강 위기 상담

    def test_default_placeholders(self, sample_report):
        md = generate_monthly_report_md(sample_report)
        assert "(사서명)" in md
        assert "(도서관명)" in md
        assert "(YYYY-MM)" in md


class TestSchoolLibrarySummary:
    def test_school_template_structure(self, sample_report):
        md = generate_school_library_summary_md(
            sample_report,
            school_name="서울중학교",
            semester_label="2026-1학기",
        )
        assert "2026-1학기" in md
        assert "서울중학교" in md
        assert "학교도서관 진흥법" in md

    def test_constitution_section_10_for_school(self, sample_report):
        md = generate_school_library_summary_md(sample_report)
        # 사서교사 = 검수·작성 의무 명시
        assert "사서교사" in md
        assert "본인 작성" in md
        assert "보조" in md

    def test_warning_about_policy_section(self, sample_report):
        md = generate_school_library_summary_md(sample_report)
        # "개선 계획·정책 제안" = 사서교사 직접 작성 강제
        assert "개선 계획" in md or "정책 제안" in md

    def test_default_placeholders_school(self, sample_report):
        md = generate_school_library_summary_md(sample_report)
        assert "(학교명)" in md
        assert "(2026-1학기)" in md
