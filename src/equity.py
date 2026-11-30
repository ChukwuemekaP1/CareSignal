"""Regional comparisons and equity indicators.

Group means with the gap (max minus min) per period. Single-country groups
(Eastern Mediterranean, South-East Asia) equal one country and must be
labelled as such wherever these outputs are displayed.
"""

import pandas as pd


def gap_by_group(quarterly: pd.DataFrame, metric: str, group: str,
                 period: str = "pandemic_phase") -> pd.DataFrame:
    """Group means per period plus the max–min gap row."""
    means = quarterly.groupby([group, period])[metric].mean().unstack().round(3)
    means.loc["GAP (max-min)"] = (means.max() - means.min()).round(3)
    return means


def extreme_systems(quarterly: pd.DataFrame, metric: str, n: int = 5,
                    phase: str | None = None) -> dict[str, pd.DataFrame]:
    """Regions with the highest and lowest mean ``metric``.

    Means are over the requested phase, or the whole panel when ``phase`` is
    None. Returns top-``n`` and bottom-``n`` with region identity.
    """
    frame = quarterly
    if phase is not None:
        frame = quarterly[quarterly["pandemic_phase"] == phase]
    means = frame.groupby("system_id")[metric].mean()
    identity = quarterly.groupby("system_id").first()[["system_name", "country_name"]]
    ranked = means.to_frame("mean").join(identity).sort_values("mean")
    return {"lowest": ranked.head(n).round(3),
            "highest": ranked.tail(n).sort_values("mean", ascending=False).round(3)}
