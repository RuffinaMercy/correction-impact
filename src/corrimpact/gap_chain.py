from corrimpact.rule import simulate


def gap_chain_changed(a, corr, w, theta):
    """Gap method with cancelling: walk left to right and keep a ledger."""
    n = len(a)
    S, old_flags, c = simulate(a, w, theta, True)

    ledger = [0] * n        # how much each person's total has moved so far
    changed = set()
    rechecked = 0

    for i in range(n):
        own = corr.get(i, 0)
        if own == 0 and ledger[i] == 0:
            continue                      # nothing moved for this person

        moved = ledger[i] + own

        if old_flags[i]:
            can_flip = -moved >= S[i] - theta     # bell could stop
        else:
            can_flip = moved > theta - S[i]       # bell could start

        if can_flip:
            rechecked += 1
            new_flag = (S[i] + moved) > theta
        else:
            new_flag = old_flags[i]

        if new_flag != old_flags[i]:
            changed.add(i)

        # what does this purchase now contribute to later bags?
        new_c = 0 if new_flag else a[i] + own
        diff = new_c - c[i]
        if diff != 0:
            for k in range(i + 1, min(n, i + w)):
                ledger[k] += diff

    return changed, rechecked