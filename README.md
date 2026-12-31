# SCM Government Insight Dashboard

[Interactive study](https://danlikendy.github.io/scm-govinsight-dashboard-project/) · [Scenario model](scenarios.py) · [Tests](tests/test_scenarios.py)

How much can a grant change a project’s reported return without changing its operating performance? This Streamlit application separates recipient cash flows, installation counts and external source diagnostics.

**Scope.** All charts and project metrics use deterministic synthetic records. No market shares, realized public benefits or causal policy effects are estimated.

## Worked example

Amounts in millions of RUB. An implementation costs 10 upfront, saves 5 annually and costs 2 annually to operate. A grant covers 20% of the initial cost.

| Recipient view | Without grant | With grant |
|---|---:|---:|
| Upfront cost | 10 | 8 |
| Annual net savings | 3 | 3 |
| Three-year ROI | −10.0% | 12.5% |
| Simple payback | 3.33 years | 2.67 years |

For net outlay C and annual net savings S, three-year ROI is (3S − C) / C. Simple payback is C / S for positive flows and positive outlay. Full reimbursement leaves ROI undefined. Zero or negative savings cannot repay a positive investment. This scenario assumes constant annual flows without discounting, taxes or terminal value. Payback beyond year three extrapolates that assumption.

Portfolio returns use summed cash flows before division. A subsidy moves part of the cost to the funder. These formulas cannot identify what would have happened without a grant.

## Explore the dashboard

- **Live cohort** filters 288 synthetic projects by launch period, region and industry. The default window covers 2025. Of 78 live systems, 32 are domestic. Portfolio outlay is 996 and annual net savings are 313, giving −5.7% over three years. Pilots and plans are excluded. Inspect or export the selected rows to reproduce the totals.
- **What if** compares one project with and without support. A second example starts from 100 installed systems. Replacements are capped by existing foreign units. Additions expand the denominator. Both examples are independent of the cohort filters.
- **Sources** optionally requests the public registry, procurement, statistics and industry portals through [experimental adapters](data_sources.py). A parsed record count does not establish coverage, validity or freshness. Zero can also indicate an unavailable endpoint or parser failure. No external rows enter the simulated indicators. Existing local SQLite files are left untouched.

## Run locally

Tested with Python 3.13. From the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip install pytest
python -m pytest -q
bash run_app.sh
```

Open [localhost](http://127.0.0.1:8501). CORS and XSRF protections are enabled. The dashboard runs without external requests to the four portals until you explicitly run diagnostics. No credentials are required.

## Evidence needed for policy analysis

A policy evaluation would require verified award dates, pre-award characteristics, observed outcomes and a credible comparison group. The current simulator contains no treated-versus-control estimator. See the [published walkthrough](https://danlikendy.github.io/scm-govinsight-dashboard-project/) for the distinction between project economics and policy impact.
