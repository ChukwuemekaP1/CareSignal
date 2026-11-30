"""Screening thresholds for the Regional Pressure Radar.

Scenario screening values, not universal clinical standards. Every threshold is
configurable: pass an override dict to the radar functions. Boundary convention
follows the task wording exactly — "above"/"below" are exclusive red cutoffs,
the amber band includes both of its endpoints:

- ICU occupancy: red above 85, amber 80–85 inclusive, else green.
- ED 4-hour performance: red below 70, amber 70–75 inclusive, else green.
- Vacancy rate: red above 10, amber 7–10 inclusive, else green.
- Burnout index: red above 70, amber 60–70 inclusive, else green.
- Elective waits: red above 1.5× the region's 2019 mean, amber 1.1–1.5×
  inclusive, else green. Missing or zero baseline yields "unavailable".
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Thresholds:
    icu_red: float = 85.0
    icu_amber_low: float = 80.0
    ed_red: float = 70.0
    ed_amber_high: float = 75.0
    vacancy_red: float = 10.0
    vacancy_amber_low: float = 7.0
    burnout_red: float = 70.0
    burnout_amber_low: float = 60.0
    elective_red_ratio: float = 1.5
    elective_amber_low_ratio: float = 1.1


DEFAULT_THRESHOLDS = Thresholds()


def with_overrides(base: Thresholds = DEFAULT_THRESHOLDS, **overrides) -> Thresholds:
    """Return a copy of ``base`` with the named fields replaced."""
    unknown = set(overrides) - set(base.__dataclass_fields__)
    if unknown:
        raise ValueError(f"Unknown threshold(s): {sorted(unknown)}")
    values = {field: getattr(base, field) for field in base.__dataclass_fields__}
    values.update(overrides)
    return Thresholds(**values)
