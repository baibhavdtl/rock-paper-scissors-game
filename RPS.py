# RPS.py - the only file you edit for this project.
#
# Idea: simulate each opponent bot using the moves WE have played, check which
# simulation keeps matching the opponent's real moves, then play the move that
# beats that bot's predicted next move.

BEAT = {"R": "P", "P": "S", "S": "R"}  # BEAT[x] = the move that beats x
PAIRS = ["RR", "RP", "RS", "PR", "PP", "PS", "SR", "SP", "SS"]

# abbey and mrugesh keep memory between matches, so we keep a copy too.
_saved = {
    "abbey": {"hist": [], "order": {p: 0 for p in PAIRS}},
    "mrugesh": {"hist": []},
}
_m = {}  # state for the current match


def _quincy(n, mine, st):
    # n = round number (0-based). Quincy cycles through a fixed pattern.
    return ["R", "R", "P", "P", "S"][(n + 1) % 5]


def _kris(n, mine, st):
    # Kris beats our previous move.
    return BEAT[mine[-1] if mine else "R"]


def _mrugesh(n, mine, st):
    # Mrugesh beats our most frequent move of the last 10.
    st["hist"].append(mine[-1] if mine else "")
    last_ten = st["hist"][-10:]
    most_frequent = max(set(last_ten), key=last_ten.count)
    if most_frequent == "":
        most_frequent = "S"
    return BEAT[most_frequent]


def _abbey(n, mine, st):
    # Abbey predicts our next move from pair frequencies, then beats it.
    prev = mine[-1] if mine else "R"
    st["hist"].append(prev)
    last_two = "".join(st["hist"][-2:])
    if len(last_two) == 2:
        st["order"][last_two] += 1
    options = [prev + "R", prev + "P", prev + "S"]
    sub = {k: st["order"][k] for k in options}
    prediction = max(sub, key=sub.get)[-1:]
    return BEAT[prediction]


MODELS = {"quincy": _quincy, "kris": _kris, "abbey": _abbey, "mrugesh": _mrugesh}


def _new_match():
    # If last match was abbey/mrugesh, keep the state they now remember.
    for name in ("abbey", "mrugesh"):
        if _m.get("best") == name:
            _saved[name] = _m["states"][name]

    def copy_state(s):
        return {k: (dict(v) if isinstance(v, dict) else list(v)) for k, v in s.items()}

    _m.clear()
    _m["mine"] = []
    _m["scores"] = {name: 0 for name in MODELS}
    _m["preds"] = {}
    _m["best"] = None
    _m["states"] = {
        "quincy": None,
        "kris": None,
        "abbey": copy_state(_saved["abbey"]),
        "mrugesh": copy_state(_saved["mrugesh"]),
    }


def player(prev_play, opponent_history=[]):
    if prev_play == "":
        _new_match()
        opponent_history.clear()
    else:
        opponent_history.append(prev_play)
        # Score each simulated bot on how well it predicted the last move.
        for name, guess in _m["preds"].items():
            if guess == prev_play:
                _m["scores"][name] += 1

    mine = _m["mine"]
    n = len(mine)

    # Each model predicts the opponent's next move.
    preds = {name: f(n, mine, _m["states"][name]) for name, f in MODELS.items()}
    _m["preds"] = preds

    best = max(MODELS, key=lambda k: _m["scores"][k])
    _m["best"] = best

    move = BEAT[preds[best]]
    mine.append(move)
    return move
