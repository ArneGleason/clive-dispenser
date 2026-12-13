"""Keep the largest connected component of a mesh. usage: python largest.py IN.glb OUT.glb"""
import sys, trimesh
m = trimesh.load(sys.argv[1], force='mesh')
parts = m.split(only_watertight=False)
big = max(parts, key=lambda p: len(p.faces))
big.export(sys.argv[2])
print(sys.argv[2], len(parts), 'components; kept', len(big.faces), 'faces')
