from src.secret_santa import load_config


def test_group_normalization():
    cfg = load_config("config/couples_and_singles.yaml")
    participants = cfg["participants"]

    groups = {p["name"]: p["group"] for p in participants}

    # Couples stay the same
    assert groups["Alice"] == "couple_A"
    assert groups["Bob"] == "couple_A"

    # Singles get automatically assigned unique groups
    assert groups["Luc"] == "group_Luc"
    assert groups["Emma"] == "group_Emma"
    assert groups["Tom"] == "group_Tom"

    # And all singles must be in different groups
    single_groups = {groups["Luc"], groups["Emma"], groups["Tom"]}
    assert len(single_groups) == 3
