from pathlib import Path
from unittest.mock import patch

import pytest
from bs4 import BeautifulSoup
from streamlit.testing.v1 import AppTest

from data_sources import GISPConnector
from scenarios import domestic_share, economics, portfolio, projects


def test_grant_only_changes_recipient_outlay():
    base = economics(10, 5, 2)
    grant = economics(10, 5, 2, 2)
    assert base.annual_net == grant.annual_net == 3
    assert base.roi == pytest.approx(-0.1)
    assert grant.roi == pytest.approx(0.125)
    assert grant.payback == pytest.approx(8 / 3)


def test_undefined_and_negative():
    assert economics(10, 5, 2, 10).roi is None
    assert economics(10, 2, 2).payback is None
    assert economics(10, 0, 1).payback is None
    assert economics(10, 0, 1).roi < -1


@pytest.mark.parametrize("value", [-1, 11, float("inf"), float("nan")])
def test_invalid_grants(value):
    with pytest.raises(ValueError):
        economics(10, 2, 1, value)


def test_weighted_return():
    rows = [dict(capex=x, savings=1, cost=0, grant=0) for x in [1, 9]]
    assert portfolio(rows).roi == pytest.approx(-0.4)
    with pytest.raises(ValueError):
        portfolio([])


def test_replacements_are_capped():
    assert domestic_share(90, 50, 10) == (1, 10)
    assert domestic_share(30, 10, 20) == (0.5, 10)
    with pytest.raises(ValueError):
        domestic_share(-1, 0, 0)


def test_reproducible_cohort():
    rows = list(projects())
    assert rows == list(projects())
    assert len(set(x["id"] for x in rows)) == 288
    live = [x for x in rows if x["stage"] == "Live" and x["month"] >= "2025-01"]
    assert len(live) == 78
    assert sum(x["domestic"] for x in live) == 32
    assert portfolio(live).roi == pytest.approx(-57 / 996)


@pytest.mark.parametrize(
    "raw,value",
    [("", None), ("0", 0), ("1 500,50 ₽", 1500.5), ("1 2", None), ("inf", None)],
)
def test_support_amount(raw, value):
    card = BeautifulSoup(f'<div class="measure-amount">{raw}</div>', "html.parser")
    assert GISPConnector()._extract_amount(card) == value


def test_streamlit_filters_and_external_isolation():
    with patch(
        "requests.Session.request", side_effect=AssertionError("Unexpected network")
    ):
        app = AppTest.from_file(
            Path(__file__).resolve().parents[1] / "local_app.py", default_timeout=45
        ).run()
        assert not app.exception
        assert app.metric[1].value == "-5.7%"
        app.selectbox[0].select("Volga").run()
        assert not app.exception
        rows = app.dataframe[3].value
        assert set(rows.region) == {"Volga"}
        assert set(rows.stage) == {"Live"}
        assert app.metric[1].value == f"{portfolio(rows.to_dict('records')).roi:.1%}"
        with patch(
            "data_sources.DataAggregator.collect_all_data",
            return_value={"solutions": []},
        ):
            before = [m.value for m in app.metric]
            app.button[0].click().run()
            assert not app.exception
            assert [m.value for m in app.metric] == before
            assert any("no verified records" in t.value for t in app.text)
