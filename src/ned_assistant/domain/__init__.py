"""Source-grounded admission assistant guides, FAQs, and prospectus staleness notices."""

from ned_assistant.domain.guides import (
    ADMISSION_GUIDES,
    PROSPECTUS_STALENESS_NOTICE,
    SUGGESTED_QUESTIONS_BILINGUAL,
    UNOFFICIAL_DISCLAIMER,
    AdmissionTopicGuide,
    get_guide_by_id,
    list_guides,
)

__all__ = [
    "ADMISSION_GUIDES",
    "PROSPECTUS_STALENESS_NOTICE",
    "SUGGESTED_QUESTIONS_BILINGUAL",
    "UNOFFICIAL_DISCLAIMER",
    "AdmissionTopicGuide",
    "get_guide_by_id",
    "list_guides",
]
