"""Source-grounded admission topic guides derived strictly from NED UG Prospectus 2025."""

from __future__ import annotations

from pydantic import BaseModel, Field

PROSPECTUS_YEAR = "2025"

PROSPECTUS_STALENESS_NOTICE = (
    "Source: NED University Undergraduate Prospectus 2025. Admission schedules, fees, "
    "seat quotas, and eligibility rules may change for later admission cycles. Always verify "
    "current requirements with the official NED Admissions Office (www.neduet.edu.pk/admission)."
)

UNOFFICIAL_DISCLAIMER = (
    "Unofficial Student-Built Assistant: This AI assistant is an independent, unofficial tool "
    "built for prospective NED University students. It is not affiliated with or endorsed by "
    "NED University of Engineering & Technology and cannot make admission decisions."
)


class AdmissionTopicGuide(BaseModel):
    """Structured quick-reference guide grounded in specific prospectus pages."""

    id: str
    title: str
    prospectus_year: str = PROSPECTUS_YEAR
    source_pages: str
    summary: str
    key_points: list[str] = Field(default_factory=list)
    sample_questions: list[str] = Field(default_factory=list)
    staleness_notice: str = PROSPECTUS_STALENESS_NOTICE


ADMISSION_GUIDES: tuple[AdmissionTopicGuide, ...] = (
    AdmissionTopicGuide(
        id="programs",
        title="Degree Programs & Faculties",
        source_pages="Foreword (PDF p. 2), Chapter 2 (pp. 8-29), Chapter 3 (pp. 31-64)",
        summary=(
            "NED University offers 33 bachelor's degree programmes across five faculties at its "
            "Karachi campuses, plus 2 bachelor's programmes (Computer Science and Civil Engineering) "
            "at the Thar Institute of Engineering, Sciences and Technology (TIEST)."
        ),
        key_points=[
            "Faculties: Civil & Petroleum Engineering; Mechanical & Manufacturing Engineering; Electrical & Computer Engineering; Chemical & Process Engineering; Architecture & Sciences (p. 8).",
            "Engineering (BE) degrees include Civil, Mechanical, Electrical, Computer Systems, Software, Electronic, Telecommunications, Biomedical, Chemical, Petroleum, Textile, Industrial & Manufacturing, Polymer, Materials, Metallurgical, and Food Engineering.",
            "BS programmes include Computer Science (BS CT), Textile Sciences, Development Studies, Computational Finance, Physics, Chemistry, and English Linguistics, plus Bachelor of Architecture (B.Arch).",
            "TIEST constituent college offers BS Computer Science and BE Civil Engineering (p. 29).",
        ],
        sample_questions=[
            "Which faculties and degree programs are offered at NED University?",
            "What undergraduate programs are offered at TIEST?",
            "NED mein kaun kaun se BS aur BE programs offer hote hain?",
        ],
    ),
    AdmissionTopicGuide(
        id="eligibility",
        title="Admission Eligibility Criteria",
        source_pages="Section 4.2 (p. 70), Section 4.3 (p. 71)",
        summary=(
            "Core eligibility requirements covering Sindh domicile, HSC or equivalent foreign "
            "qualifications, minimum aggregate percentages, and passing-year limits."
        ),
        key_points=[
            "Applicant must be domiciled in Sindh Province, except for reserved categories and category R-1(g) (Sec. 4.2.1, p. 70).",
            "Must have passed HSC from an authorised Pakistani Board or an equivalent foreign examination (e.g., A-Level with IBCC Equivalence Certificate) within the three years prior to application (Sec. 4.2.2, p. 70).",
            "Minimum 60% aggregate marks required for BE and BS (CT) programmes; minimum 50% aggregate marks for all other BS programmes (Sec. 4.2.2(b), p. 70).",
            "HSC-I candidates awaiting HSC-II results may apply with at least 57% in HSC-I (or 50% for BS programmes other than BS (CT)) (Sec. 4.2.2(b)(iii), p. 70).",
        ],
        sample_questions=[
            "What is the minimum eligibility percentage for Computer Systems Engineering?",
            "What are the IBCC equivalence rules for A-Level applicants?",
            "Engineering mein dakhla ke liye kam az kam kitne percentage chahiye?",
        ],
    ),
    AdmissionTopicGuide(
        id="documents",
        title="Required Documents",
        source_pages="Section 4.1.4 (p. 69), Section 4.3.1 (p. 71)",
        summary=(
            "Original documents required to be submitted by candidates whose names appear on the "
            "merit list when called for admission."
        ),
        key_points=[
            "Printed and signed online Application Form (Sec. 4.1.2(a), p. 69).",
            "Domicile of Sindh Province (Sec. 4.1.4(i)(a), p. 69).",
            "Affidavit of non-political activities (Sec. 4.1.4(i)(b), p. 69).",
            "HSC / DAE Marks Sheet or Equivalent Marks Sheet (Sec. 4.1.4(i)(c), p. 69).",
            "IBCC Equivalence Certificate and Grade Sheets for foreign examinations, if applicable (Sec. 4.1.4(i)(d), p. 69).",
            "Hafiz-e-Quran Certificate and Migration Certificate, where applicable (Sec. 4.1.4(i)(e)-(f), p. 69).",
        ],
        sample_questions=[
            "What original documents are required when called for admission?",
            "Dakhla ke waqt kaun se kagazat jama karwane hote hain?",
        ],
    ),
    AdmissionTopicGuide(
        id="procedures",
        title="Admission Procedure & Merit",
        source_pages="Section 4.1 (p. 69), Section 4.4 (p. 71)",
        summary=(
            "Step-by-step online application workflow, processing fee, category rules, and merit "
            "calculation overview."
        ),
        key_points=[
            "Apply online via www.neduet.edu.pk/admission and print/sign the Application Form (Sec. 4.1.1-4.1.2, p. 69).",
            "Pay the application processing fee of Rs. 5,000/- in designated bank branches (Sec. 4.1.2(c), p. 69).",
            "Applicants may apply under more than one category in the same online process, but an application cannot later be transferred to another category (Sec. 4.1.2(d), 4.1.3, p. 69).",
            "TIEST applicants follow the same online application process and criteria (Sec. 4.1.2(b), p. 69).",
        ],
        sample_questions=[
            "How do I apply online for NED undergraduate admissions?",
            "What is the merit formula and aggregate calculation?",
            "NED mein online dakhla ka tareeqa aur merit kaise banta hai?",
        ],
    ),
    AdmissionTopicGuide(
        id="fees",
        title="Fee Structure & Refund Policy",
        source_pages="Section 8.1 (p. 93), Section 8.6 (p. 94)",
        summary=(
            "Non-refundable admission fees, per-semester tuition & facilitation charges for "
            "Main/LEJ/City and TIEST campuses, and fee refund policy."
        ),
        key_points=[
            "Main/LEJ/City One-Time Admission Fee (Locals): Rs. 51,930/- for all BE, BS & B.Arch except BS (CT); Rs. 56,390/- for BS (CT); Rs. 336,630/- for Foreigners (Sec. 8.1.1(a), p. 93).",
            "Main/LEJ/City Semester (Tuition & Exam) Fee: Rs. 51,170/- (BE/BS/B.Arch except BS CT) or Rs. 56,600/- (Local BS CT), plus Rs. 7,875/- Students Facilitation Charges (Sec. 8.1.1(b), p. 93).",
            "TIEST Campus: Rs. 52,770/- one-time Admission Fee; Rs. 56,600/- Semester Fee; Rs. 11,495/- Students Facilitation Charges (Sec. 8.1.2, p. 93).",
            "Additional department fees: Studio Fee Rs. 2,200/- (Architecture); Bench Fee Rs. 1,800/- (BS Chemistry); Single course Rs. 7,500/- (Sec. 8.1.1, p. 93).",
            "See Section 8.6 (p. 94) for admission cancellation and Self-Finance fee refund deductions.",
        ],
        sample_questions=[
            "What is the admission and semester fee for BS (CT) at Main Campus?",
            "What is the fee structure for TIEST campus?",
            "What is the fee refund policy if I cancel admission?",
            "First year ki admission aur semester fees kitni hai?",
        ],
    ),
    AdmissionTopicGuide(
        id="faqs",
        title="Frequently Asked Questions",
        source_pages="Prospectus 2025 (Chapters 4, 5, 8)",
        summary=(
            "Quick bilingual questions commonly asked by prospective NED students and parents."
        ),
        key_points=[
            "Regular vs Self-Finance schemes have distinct seat categories (R-series vs SF-series) and fee structures.",
            "Merit and Need-based scholarships are available against tuition fees subject to availability of funds (Sec. 8.1.1, p. 93).",
            "This assistant covers the Undergraduate Prospectus 2025 only; postgraduate (MS/PhD) inquiries should be directed to the NED Admissions Office.",
        ],
        sample_questions=[
            "What is the difference between Regular and Self-Finance schemes?",
            "How many seats are in Regular Scheme R-1(a)?",
            "Regular aur Self Finance mein kya farq hai?",
            "Kya NED mein merit ya need-based scholarship milti hai?",
        ],
    ),
)

SUGGESTED_QUESTIONS_BILINGUAL: tuple[dict[str, str], ...] = (
    {
        "label": "First-year fee structure (EN)",
        "query": "What is the admission and semester fee structure for first year at Main Campus?",
        "language": "english",
    },
    {
        "label": "Merit aggregate formula (EN)",
        "query": "What is the merit formula and aggregate calculation for undergraduate admissions?",
        "language": "english",
    },
    {
        "label": "CSE eligibility criteria (EN)",
        "query": "What are the eligibility criteria and required percentage for Computer Systems Engineering?",
        "language": "english",
    },
    {
        "label": "Required documents (EN)",
        "query": "What original documents are required at the time of admission?",
        "language": "english",
    },
    {
        "label": "BCIT fees (Roman Urdu)",
        "query": "BCIT ki admission aur semester fees kitni hai?",
        "language": "roman_urdu",
    },
    {
        "label": "Dakhla tareeqa & kagazat (Roman Urdu)",
        "query": "NED mein dakhla ka tareeqa aur zaroori kagazat kya hain?",
        "language": "roman_urdu",
    },
)


def list_guides() -> list[AdmissionTopicGuide]:
    """Return all structured admission topic guides."""
    return list(ADMISSION_GUIDES)


def get_guide_by_id(guide_id: str) -> AdmissionTopicGuide | None:
    """Look up a topic guide by its identifier."""
    for guide in ADMISSION_GUIDES:
        if guide.id == guide_id:
            return guide
    return None
