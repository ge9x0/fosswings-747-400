"""Shton mikrostrukturën e bojës pa ndryshuar tekstin, ndriçimin dhe rrjetën e kabinës."""
from pathlib import Path
import json

EXT = 'ASOBO_material_detail_map'
URI = '../texture/B744_PAINT_DETAIL_NORM.png'
# Shkalla e përsëritjes dhe intensiteti janë zgjedhje vizuale për provë në kabinë.
PAINT = {
    'Cockpit_MCP': (4, .26), 'Cockpit_MCP_LIT': (4, .26),
    'Cockpit_Panel_NEW': (8, .32), 'Cockpit_OH_LIT': (6, .28),
    'Cockpit_OH1_LIT': (6, .28), 'Cockpit_Pedestal_LIT': (6, .28),
    'Cockpit_Pedestal1_NEW': (6, .28), 'Cockpit_Pedestal1_NEW_LIT': (6, .28),
    'Cockpit_TQ': (4, .25), 'Cockpit_TQ_LIT': (4, .25),
    'Cockpit_Seats': (2, .14), 'Cockpit_floor': (10, .12),
}


def shto(g):
    materials = [m for m in g['materials'] if m['name'] in PAINT]
    if not materials:
        raise ValueError('Nuk u gjet asnjë panel për bojën')
    if EXT not in g['extensionsUsed']:
        g['extensionsUsed'].append(EXT)
    images = g['images']
    source = next((i for i, x in enumerate(images) if x.get('uri') == URI), len(images))
    if source == len(images):
        images.append(dict(uri=URI, name=Path(URI).stem, mimeType='image/png'))
    tex = dict(sampler=0, source=source)
    if tex not in g['textures']:
        g['textures'].append(tex)
    index = g['textures'].index(tex)
    for m in materials:
        repeat, strength = PAINT[m['name']]
        m.setdefault('extensions', {})[EXT] = dict(
            UVScale=repeat, detailNormalTexture=dict(index=index, scale=strength))
    # Sediljet marrin një hartë tekstile të veçantë, nga pëlhurë origjinale.
    seats = next((m for m in g['materials'] if m.get('name') == 'Cockpit_Seats'), None)
    seat_uri = '../texture/B744_SEAT_FABRIC_NORM.png'
    if seats and (Path(__file__).resolve().parents[1] / 'projekti/PackageSources/SimObjects/Airplanes/FossWings_B744/texture/B744_SEAT_FABRIC_NORM.png').is_file():
        source2 = next((i for i, x in enumerate(images) if x.get('uri') == seat_uri), len(images))
        if source2 == len(images):
            images.append(dict(uri=seat_uri, name='B744_SEAT_FABRIC_NORM', mimeType='image/png'))
        tex2 = dict(sampler=0, source=source2)
        if tex2 not in g['textures']:
            g['textures'].append(tex2)
        seats.setdefault('extensions', {})[EXT] = dict(UVScale=2.0, detailNormalTexture=dict(index=g['textures'].index(tex2), scale=.16))
    return len(materials)


def shto_jashte(g):
    paints = {
        'Exterior_Fuselage_Paint': (24, .12),
        'Exterior_VStab': (18, .10), 'Exterior_Wings1': (20, .09),
        'Exterior_Wings2': (20, .09), 'Exterior_HStab': (18, .10),
        'GE_engine_1': (14, .10), 'GE_engine_2': (14, .10),
        'GE_engine_3': (14, .10), 'GE_engine_4': (14, .10),
        'GE_engine_pylon': (18, .08), 'Exterior_Gear': (12, .10),
    }
    materials = [m for m in g['materials'] if m.get('name') in paints]
    if len(materials) != len(paints):
        raise ValueError(f'Materialet e jashtme mungojnë: {len(materials)}/{len(paints)}')
    if EXT not in g['extensionsUsed']:
        g['extensionsUsed'].append(EXT)
    source = next((i for i, x in enumerate(g['images']) if x.get('uri') == URI), len(g['images']))
    if source == len(g['images']):
        g['images'].append(dict(uri=URI, name=Path(URI).stem, mimeType='image/png'))
    tex = dict(sampler=0, source=source)
    if tex not in g['textures']:
        g['textures'].append(tex)
    index = g['textures'].index(tex)
    for m in materials:
        repeat, strength = paints[m['name']]
        m.setdefault('extensions', {})[EXT] = dict(UVScale=repeat, detailNormalTexture=dict(index=index, scale=strength))
    gear = next(m for m in materials if m['name'] == 'Exterior_Gear')
    rubber_uri = '../texture/B744_GEAR_RUBBER_NORM.png'
    source2 = next((i for i, x in enumerate(g['images']) if x.get('uri') == rubber_uri), len(g['images']))
    if source2 == len(g['images']):
        g['images'].append(dict(uri=rubber_uri, name='B744_GEAR_RUBBER_NORM', mimeType='image/png'))
    tex2 = dict(sampler=0, source=source2)
    if tex2 not in g['textures']:
        g['textures'].append(tex2)
    gear.setdefault('extensions', {})[EXT] = dict(UVScale=12, detailNormalTexture=dict(index=g['textures'].index(tex2), scale=.1))
    return len(materials)


if __name__ == '__main__':
    root = Path(__file__).resolve().parents[1]
    path = root / 'projekti/PackageSources/SimObjects/Airplanes/FossWings_B744/model/B744_Interior.gltf'
    if not (path.parent / URI).is_file():
        raise FileNotFoundError(URI)
    original = path.read_text()
    model = json.loads(original)
    print('Materiale me detaje:', shto(model))
    result = json.dumps(model)
    if result != original:
        tmp = path.with_suffix('.gltf.tmp')
        tmp.write_text(result)
        tmp.replace(path)
