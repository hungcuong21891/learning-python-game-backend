def clamp_score(s: int, lo: int, hi: int) -> int:
    if s < lo:
        return lo
    elif s > hi:
        return hi
    else:
        return s
