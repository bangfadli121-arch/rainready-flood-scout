import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from core import Place, analyse, extract_city, render_card, risk_band, scout

PLACE = Place("Jakarta", "Indonesia", "Jakarta", -6.2, 106.8, "Asia/Jakarta")


def fake_forecast(prob=90, mm=6.0, code=95):
    times = [f"2026-12-14T{h:02d}:00" for h in range(24)]
    return {
        "timezone": "Asia/Jakarta",
        "current": {"time": "2026-12-14T08:15", "temperature_2m": 29.0,
                    "relative_humidity_2m": 88, "precipitation": 2.0,
                    "weather_code": 63, "wind_speed_10m": 14.0},
        "hourly": {
            "time": times,
            "precipitation_probability": [prob] * 24,
            "precipitation": [mm] * 24,
            "weather_code": [code] * 24,
        },
    }


def test_extract_city():
    assert extract_city("Check rain and flood risk in Jakarta tonight") == "Jakarta"
    assert extract_city("Will it rain in London tomorrow?") == "London"
    assert extract_city("cek hujan dan banjir di Surabaya besok") == "Surabaya"
    assert extract_city("hello") == ""


def test_severe_analysis():
    a = analyse(PLACE, fake_forecast())
    assert a["band"] in ("HIGH", "SEVERE")
    assert a["storm_next_12h"] is True
    assert a["max_prob_12h"] == 90
    assert a["total_mm_12h"] == 72.0
    card = render_card(a)
    assert "Jakarta" in card and "Do now:" in card and "Open-Meteo" in card


def test_dry_analysis():
    a = analyse(PLACE, fake_forecast(prob=5, mm=0.0, code=1))
    assert a["band"] == "LOW"
    assert a["first_wet_hour"] is None
    assert a["best_window"]["max_prob"] == 5


def test_risk_band_edges():
    assert risk_band(0) == "LOW"
    assert risk_band(20) == "MODERATE"
    assert risk_band(45) == "HIGH"
    assert risk_band(70) == "SEVERE"


def test_scout_no_city_greets():
    reply, city = scout("", last_city=None)
    assert "RainReady" in reply and city is None


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_"):
            fn()
            print(f"PASS {name}")
    print("ALL TESTS PASSED")
