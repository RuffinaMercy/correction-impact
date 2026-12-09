from corrimpact.rule import simulate


def gap_changed(a, corr, w, theta):
    """Our way: use each decision's gap to skip people who cannot change."""
    n = len(a)
    S, old_flags, c = simulate(a, w, theta, False)

    # who had a corrected purchase in their bag? (same as the old way)
    affected = set()
    for j in corr:
        for i in range(j, min(n, j + w)):
            affected.add(i)

    changed = set()
    rechecked = 0
    for i in sorted(affected):
        start = max(0, i - w + 1)
        shift = sum(d for j, d in corr.items() if start <= j <= i)

        if old_flags[i]:
            gap = S[i] - theta       # room before the bell stops ringing
            can_flip = -shift >= gap
        else:
            gap = theta - S[i]       # room before the bell starts ringing
            can_flip = shift > gap

        if can_flip:                 # only now do the "expensive" recheck
            rechecked += 1
            new_total = S[i] + shift
            if (new_total > theta) != old_flags[i]:
                changed.add(i)

    return changed, rechecked