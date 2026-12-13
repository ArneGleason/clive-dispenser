"""Close small holes in a quad mesh with a zig-zag strip of quads (an odd-sided hole ends in one triangle).
usage: python fill_quad_holes.py IN.obj OUT.obj"""
import sys
L = open(sys.argv[1]).read().splitlines()
V = [l for l in L if l.startswith('v ')]
F = [[int(t.split('/')[0]) - 1 for t in l.split()[1:]] for l in L if l.startswith('f ')]
half = {(f[i], f[(i + 1) % len(f)]) for f in F for i in range(len(f))}
bnd = {a: b for a, b in half if (b, a) not in half}     # boundary half-edges a->b
new = []
while bnd:
    s = next(iter(bnd)); loop = [s]; x = bnd.pop(s)
    while x != s: loop.append(x); x = bnd.pop(x)
    loop = loop[::-1]                                     # new faces run opposite to the boundary
    l, r = 0, len(loop) - 1
    while r - l >= 3:
        new.append([loop[l], loop[l + 1], loop[r - 1], loop[r]]); l += 1; r -= 1
    if r - l == 2: new.append([loop[l], loop[l + 1], loop[r]])   # odd loop ends in one triangle
    print('filled a', len(loop), '-sided hole', '(one triangle)' if len(loop) % 2 else '')
with open(sys.argv[2], 'w') as fh:
    fh.write('\n'.join(V) + '\n'); fh.write(''.join('f ' + ' '.join(str(i + 1) for i in f) + '\n' for f in F + new))
