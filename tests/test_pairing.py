from src.secret_santa import load_config, generate_pairs, is_forbidden
import random


def test_pairing_respects_rules():
    cfg = load_config("config/couples_and_singles.yaml")
    participants = cfg["participants"]

    pairs = generate_pairs(
        participants,
        cfg["forbidden_pairs"],
        cfg["disallow_same_group"],
    )

    # 1. Nobody gives to themselves
    for giver, receiver in pairs:
        assert giver != receiver

    # 2. No forbidden pairs or same-group couples
    for giver, receiver in pairs:
        assert not is_forbidden(
            giver,
            receiver,
            participants,
            cfg["forbidden_pairs"],
            cfg["disallow_same_group"],
        )


def test_pairing_impossible_for_two_in_same_group():
    cfg = load_config("config/couples_only.yaml")
    participants = cfg["participants"]

    # Two people in the same group cannot gift each other => no solution
    # generate_pairs() would loop forever -> so we detect impossibility

    # Let's modify your script (later) to raise a specific exception after X retries.
    # But for now we check that we cannot get a valid solution by sampling.

    random.seed(0)

    # Try several times — all should be invalid
    for _ in range(20):
        receivers = list(p["name"] for p in participants)
        random.shuffle(receivers)
        pairs = list(zip((p["name"] for p in participants), receivers))
        ok = True
        for giver, receiver in pairs:
            if giver == receiver:
                ok = False
            if is_forbidden(
                giver,
                receiver,
                participants,
                cfg["forbidden_pairs"],
                cfg["disallow_same_group"],
            ):
                ok = False
        assert not ok
