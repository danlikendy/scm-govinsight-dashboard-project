"""Synthetic implementation cohorts and explicit three-year project economics."""

from dataclasses import dataclass
from math import isfinite
from random import Random


@dataclass(frozen=True)
class Economics:
    upfront: float
    annual_net: float
    roi: float | None
    payback: float | None


def economics(capex, annual_savings, annual_cost, grant=0):
    """Recipient perspective, constant yearly flows and no discounting."""
    values = (capex, annual_savings, annual_cost, grant)
    if any(not isfinite(x) or x < 0 for x in values) or grant > capex:
        raise ValueError("Expected nonnegative inputs and grant no larger than capex")
    upfront = capex - grant
    net = annual_savings - annual_cost
    roi = (3 * net - upfront) / upfront if upfront else None
    payback = upfront / net if upfront and net > 0 else None
    return Economics(upfront, net, roi, payback)


def portfolio(rows):
    """Aggregate cash flows before computing ratios."""
    rows = list(rows)
    if not rows:
        raise ValueError("Select at least one project")
    return economics(
        *(
            sum(row[key] for row in rows)
            for key in ("capex", "savings", "cost", "grant")
        )
    )


def domestic_share(domestic, replacements, additions):
    """Start from 100 installed systems and replace foreign units only."""
    if (
        any(type(x) is not int or x < 0 for x in (domestic, replacements, additions))
        or domestic > 100
    ):
        raise ValueError("Invalid installation counts")
    used = min(replacements, 100 - domestic)
    return (domestic + used + additions) / (100 + additions), used


def projects():
    """One row per hypothetical project. All money fields are in millions of RUB."""
    rng = Random(42)
    for i in range(288):
        capex = rng.randint(4, 30)
        yield {
            "id": f"SCM-{i + 1:03}",
            "month": f"{2024 + i // 144}-{i // 12 % 12 + 1:02}",
            "region": rng.choice(["Central", "Volga", "Ural", "Siberia"]),
            "industry": rng.choice(["Retail", "Manufacturing", "Transport"]),
            "stage": rng.choice(["Live", "Live", "Live", "Pilot", "Planned"]),
            "domestic": rng.choice([True, False]),
            "capex": capex,
            "savings": rng.randint(1, 13),
            "cost": rng.randint(1, 4),
            "grant": rng.randint(0, capex // 2),
            "program": ("Training", "Integration", "Migration")[i % 3],
        }
