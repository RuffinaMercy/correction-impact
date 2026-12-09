from corrimpact.rule import simulate


def truth_changed(a, corr, w, theta, block):
    """Apply the corrections, recompute everything, and list which decisions changed."""
    _, old_flags, _ = simulate(a, w, theta, block)
    a_new = a[:]
    for j, d in corr.items():
        a_new[j] += d
    _, new_flags, _ = simulate(a_new, w, theta, block)
    return {i for i in range(len(a)) if old_flags[i] != new_flags[i]}