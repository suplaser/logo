import re
from decimal import Decimal as D

def expand(d):
    """Decode our explicit-command SVG subset, including reflected control points."""
    x = y = D(0)
    sub = None
    prev = None
    res = []
    for cmd, args in re.findall('([a-zA-Z])([^a-zA-Z]*)', d):
        op = cmd.upper()
        a = list(map(D, re.findall('-?\\d+(?:\\.\\d+)?', args)))
        assert len(a) == dict(M=2, L=2, H=1, V=1, A=7, S=4, C=6, T=2, Q=4, Z=0)[op]
        if op == 'Z':
            assert sub is not None
            x, y = sub
            prev = None
            sub = None
            res.append(('Z',))
            continue
        if cmd.islower():
            for j in range(5 if op == 'A' else 0, len(a)):
                a[j] += y if j % 2 == (0 if op in ['V', 'A'] else 1) else x
        if op == 'M':
            assert sub is None
            sub = tuple(a)
        if op == 'H':
            op = 'L'
            a.append(y)
        if op == 'V':
            op = 'L'
            a.insert(0, x)
        if op in 'ST':
            op = 'C' if op == 'S' else 'Q'
            a = ([2 * x - prev[1], 2 * y - prev[2]] if prev and prev[0] == op else [x, y]) + a
        x, y = a[-2:]
        prev = (op, *a[-4:-2]) if op in 'CQ' else None
        res.append((op, *a))
    assert sub is None
    return res

def form(v):
    return '0' if not v else format(v.normalize(), 'f')

def emit(c, args):
    return c + ' '.join(map(form, args)).replace(' -', '-')

def opt(d):
    """Prefer short H/V and exact reflected curves, then verify geometry."""
    x = y = D(0)
    prev = None
    out = []
    openPath = False
    for op, args in re.findall('([A-Z])([^A-Z]*)', d):
        a = list(map(D, args.split()))
        if op == 'M':
            assert not openPath
            x, y = a
            start = (x, y)
            openPath = True
            prev = None
            out.append(emit('M', a))
            continue
        assert openPath
        if op == 'Z':
            x, y = start
            prev = None
            openPath = False
            out.append('Z')
            continue
        if op == 'H':
            a = [a[0], y]
            op = 'L'
        if op == 'V':
            a = [x, a[0]]
            op = 'L'
        xx, yy = a[-2:]
        dx = xx - x
        dy = yy - y
        assert dx or dy
        if op == 'L' and (dx == 0 or dy == 0):
            cmd = 'V' if not dx else 'H'
            v = yy if not dx else xx
            r = dy if not dx else dx
            options = [emit(cmd.lower(), [r]), emit(cmd, [v])]
        else:
            assert op in 'LACQ'
            skip = 5 if op == 'A' else 0
            cmd = op
            if op in 'CQ' and prev and (prev[0] == op) and ((2 * x - prev[1], 2 * y - prev[2]) == tuple(a[:2])):
                cmd = 'S' if op == 'C' else 'T'
                a = a[2:]
            rel = a[:skip] + [v - (x if i % 2 == 0 else y) for i, v in enumerate(a[skip:])]
            options = [emit(cmd.lower(), rel), emit(cmd, a)]
        out.append(min(options, key=len))
        if op in 'CQ':
            prev = (op, *list(map(D, args.split()))[-4:-2])
        else:
            prev = None
        x, y = (xx, yy)
    assert not openPath
    result = ''.join(out)
    assert expand(d) == expand(result), (d, result)
    return result

def place(d, x=0, y=0, scale=1, precision=3, compact=True):
    """Flatten a master transform and round once, before choosing relative commands."""
    factor = D(str(scale))
    origin = (D(str(x)), D(str(y)))
    out = []
    for command, *args in expand(d):
        values = []
        for i, v in enumerate(args):
            if command == 'A' and i < 5:
                value = v * factor if i < 2 else v
            else:
                value = v * factor + origin[(i - (5 if command == 'A' else 0)) % 2]
            values.append(form(round(value, precision)))
        out.append(command + ' '.join(values))
    raw = ''.join(out)
    return opt(raw) if compact else raw
