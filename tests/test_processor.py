import pytest
import pandas as pd
from processor import extract_freight, match_article

def test_extract_freight():
    assert extract_freight("Freight cost is 120.50 USD") == "120.50"
    assert extract_freight("Shipping: 45,00 EUR") == "45,00"
    assert extract_freight("Versandkosten: 10.00") == "10.00"
    assert extract_freight("No freight here") is None

def test_match_article_success():
    df_master = pd.DataFrame({
        'HS': ['8413 91', '1234 56'],
        'Art': ['NMP5076951', 'ABC-123'],
        'Desc': ['Stator description', 'Another part']
    })

    hs, desc, status, note = match_article('NMP5076951', df_master, "STATOR-NMP5076951")
    assert status == "GREEN"
    assert hs == "8413 91"
    assert desc == "Stator description"

def test_match_article_yellow_fallback():
    df_master = pd.DataFrame(columns=['HS', 'Art', 'Desc'])

    hs, desc, status, note = match_article('UNKNOWN', df_master, "STATOR-UNKNOWN")
    assert status == "YELLOW"
    assert hs == "8413 91 00 900"
    assert "Teile für Pumpen" in desc

def test_match_article_red_fail():
    df_master = pd.DataFrame(columns=['HS', 'Art', 'Desc'])

    hs, desc, status, note = match_article('UNKNOWN', df_master, "Random item")
    assert status == "RED"
    assert hs == ""
