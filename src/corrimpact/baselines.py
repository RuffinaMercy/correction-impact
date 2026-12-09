from corrimpact.rule import simulate


def truth_changed(a, corr, w, theta, block):
    """Apply the corrections, recompute everything, and list which decisions changed."""
    _, old_flags, _ = simulate(a, w, theta, block)
    a_new = a[:]
    for j, d in corr.items():
        a_new[j] += d
    _, new_flags, _ = simulate(a_new, w, theta, block)
    return {i for i in range(len(a)) if old_flags[i] != new_flags[i]}


def lineage_changed(a, corr, w, theta):
    """Old way: recheck everyone whose bag holds a corrected purchase."""
    n = len(a)
    S, old_flags, c = simulate(a, w, theta, False)

    # 1. Who had a corrected purchase in their bag?
    affected = set()
    for j in corr:
        for i in range(j, min(n, j + w)):
            affected.add(i)

    # 2. Recheck each of them
    changed = set()
    for i in sorted(affected):
        start = max(0, i - w + 1)
        shift = sum(d for j, d in corr.items() if start <= j <= i)
        new_total = S[i] + shift
        if (new_total > theta) != old_flags[i]:
            changed.add(i)

    return changed, len(affected)