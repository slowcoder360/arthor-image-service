"""Red tests for homepage-mocks. Orchestrator-owned."""

from app.homepage_mocks.plan import generate_mocks, plan_mocks


def _provider(prompt):
    _provider.calls += 1
    return b"img:" + prompt.encode()


def setup_function():
    _provider.calls = 0


def test_ac1_three_directions_in_order():
    facts = {"business_name": "Acme HVAC", "money_phrase": "furnace repair"}
    got = plan_mocks(facts, _provider)
    assert [row["direction"] for row in got] == [
        "form_forward",
        "proof_forward",
        "services_forward",
    ]


def test_ac2_prompt_contains_business_name_and_bytes():
    facts = {"business_name": "Acme HVAC", "money_phrase": "furnace repair"}
    got = plan_mocks(facts, _provider)
    assert len(got) == 3
    assert all("Acme HVAC" in row["prompt"] for row in got)
    assert all(isinstance(row["image_bytes"], bytes) and row["image_bytes"] for row in got)


def test_ac3_second_call_reuses_run_and_skips_provider():
    facts = {"business_name": "Acme HVAC", "money_phrase": "furnace repair"}
    first = generate_mocks("site-1", facts, _provider)
    calls_after_first = _provider.calls
    second = generate_mocks("site-1", facts, _provider)
    assert second["run_id"] == first["run_id"]
    assert _provider.calls == calls_after_first


def test_ac4_result_has_no_html():
    facts = {"business_name": "Acme HVAC", "money_phrase": "furnace repair"}
    got = generate_mocks("site-2", facts, _provider)
    assert "html" not in got
