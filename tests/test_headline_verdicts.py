from panda_federation_tools.server import _verdict_counts


def test_retraction_wins_in_wrapper_counts():
    items = [
        {"verdict": "verified", "integrity": {"isRetracted": True}},
        {"verdict": "verified", "isRetracted": True},
        {"verdict": "verified", "integrity": {"isRetracted": False}},
        {"error": "source unavailable"},
    ]
    assert _verdict_counts(items) == {"retracted": 2, "verified": 1, "error": 1}
