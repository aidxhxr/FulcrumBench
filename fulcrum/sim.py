def elastic(m1, v1, m2, v2):
    s = m1 + m2
    return ((m1 - m2) * v1 + 2 * m2 * v2) / s, ((m2 - m1) * v2 + 2 * m1 * v1) / s


def chain(m, x, v, wall=False, max_events=200):
    x, v = list(x), list(v)
    n, count = len(m), 0
    while count < max_events:
        cand = []
        for i in range(n - 1):
            dv = v[i] - v[i + 1]
            if dv > 1e-12:
                cand.append(((x[i + 1] - x[i]) / dv, i))
        if wall and v[0] < -1e-12:
            cand.append((-x[0] / v[0], -1))
        if not cand:
            return v, count
        cand.sort()
        if len(cand) > 1 and cand[1][0] - cand[0][0] < 1e-6:
            return None
        dt, i = cand[0]
        x = [xi + vi * dt for xi, vi in zip(x, v)]
        if i < 0:
            v[0] = -v[0]
        else:
            v[i], v[i + 1] = elastic(m[i], v[i], m[i + 1], v[i + 1])
        count += 1
    return None
