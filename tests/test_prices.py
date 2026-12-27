from bs4 import BeautifulSoup
from data_sources import EISConnector


def test_procurement_price():
    def parse(text):
        item = BeautifulSoup(f'<div class="price-block__value">{text}</div>', "html.parser")
        return EISConnector()._extract_price(item)

    assert parse("1 234 567,89 ₽") == 1234567.89
    assert parse("0,00 ₽") == 0
    for missing in ("", "—", "NaN", "inf", "-1"):
        assert parse(missing) is None
