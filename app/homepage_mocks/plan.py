"""Homepage mock planning."""

DIRECTIONS = ("form_forward", "proof_forward", "services_forward")

_RUNS: dict = {}


def plan_mocks(facts, provider):
    name = facts["business_name"]
    phrase = facts.get("money_phrase", "")
    rows = []
    for direction in DIRECTIONS:
        prompt = f"{name} homepage {direction} for {phrase}"
        rows.append(
            {
                "direction": direction,
                "prompt": prompt,
                "image_bytes": provider(prompt),
            }
        )
    return rows


def generate_mocks(site_id, facts, provider):
    cached = _RUNS.get(site_id)
    if cached is not None:
        return cached
    run = {"run_id": f"{site_id}-1", "mocks": plan_mocks(facts, provider)}
    _RUNS[site_id] = run
    return run
