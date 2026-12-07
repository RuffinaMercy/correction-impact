def simulate(a, w, theta, block):
    """Recompute every decision from scratch (slow, but obviously correct)."""
    n = len(a)
    S = [0] * n            # the window total for each decision
    flags = [False] * n    # True means "flagged"
    c = [0] * n            # how much each transaction adds to LATER windows
    for i in range(n):
        start = max(0, i - w + 1)
        S[i] = a[i] + sum(c[start:i])
        flags[i] = S[i] > theta
        if block and flags[i]:
            c[i] = 0
        else:
            c[i] = a[i]
    return S, flags, c