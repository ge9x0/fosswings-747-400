"""INBD CRT dhe LWR CRT: i njëjti xham vizatohet edhe me teksturën e ekranit tjetër. sjellja.py zgjedh cili duket.
Kështu nuk ngarkohet avionikë e dytë (ajo do t'i dëgjonte dy herë butonat)."""
import copy, json
from pathlib import Path
SHTESE = {'SCREEN_ND1': ['EICAS2', 'PFD1'], 'SCREEN_ND2': ['EICAS2', 'PFD2'], 'SCREEN_EICAS2': ['EICAS1', 'ND1', 'ND2']}

def shto_ekrane(g):
    N = {n.get('name'): i for i, n in enumerate(g['nodes'])}; k = 0
    for host, L in SHTESE.items():
        for t in L:
            emri = f'{host}_{t}'
            if emri in N: continue
            src = g['nodes'][N[host]]; mat = g['meshes'][g['nodes'][N['SCREEN_' + t]]['mesh']]['primitives'][0]['material']
            m = copy.deepcopy(g['meshes'][src['mesh']]); m['name'] = emri; m['primitives'][0]['material'] = mat; g['meshes'].append(m)
            n = copy.deepcopy(src); n['name'] = emri; n['mesh'] = len(g['meshes']) - 1; n.setdefault('extensions', {})['ASOBO_unique_id'] = dict(id=emri); g['nodes'].append(n); i = len(g['nodes']) - 1; k += 1
            prind = next((p for p in g['nodes'] if N[host] in p.get('children', [])), None)
            (prind['children'] if prind else g['scenes'][g.get('scene', 0)]['nodes']).append(i)
    return k

if __name__ == '__main__':
    p = Path(__file__).resolve().parents[1] / 'projekti/PackageSources/SimObjects/Airplanes/FossWings_B744/model/B744_Interior.gltf'
    g = json.loads(p.read_text()); k = shto_ekrane(g); print('ekrane shtesë', k)
    if k: t = p.with_suffix('.gltf.tmp'); t.write_text(json.dumps(g)); t.replace(p)
