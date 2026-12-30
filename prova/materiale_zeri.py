"""Verifikim lokal i kabinës dhe i tingujve të paketës burimore."""
import json
from pathlib import Path
import struct
import wave
import xml.etree.ElementTree as ET

base = Path(__file__).resolve().parents[1] / 'projekti/PackageSources/SimObjects/Airplanes/FossWings_B744'
model = base / 'model/B744_Interior.gltf'
g = json.loads(model.read_bytes())

def png(path, size):
    with path.open('rb') as f:
        header = f.read(24)
    assert header[:8] == b'\x89PNG\r\n\x1a\n' and struct.unpack('>II', header[16:]) == (size, size), path
    ET.parse(str(path) + '.xml')

for panel in ['BOLTS', 'CIRCUIT_BREAKER', 'CIRCUIT_BREAKER_2', 'MAIN_3', 'STICKER']:
    for suffix in ['ALBD','COMP','NORM']:
        png(base / f'texture/COCKPIT_{panel}_{suffix}.png', 4096)
ext = 'ASOBO_material_detail_map'
assert ext in g['extensionsUsed']
paint = base / 'texture/B744_PAINT_DETAIL_NORM.png'
png(paint, 1024)
names = set()
for m in g['materials']:
    detail = m.get('extensions', {}).get(ext, {}).get('detailNormalTexture')
    if detail:
        image = g['images'][g['textures'][detail['index']]['source']]
        if (model.parent / image['uri']).resolve() == paint:
            assert detail['scale'] > 0
            names.add(m['name'])
assert len(names) == 11, names
seat = next(m for m in g['materials'] if m['name'] == 'Cockpit_Seats')
seat_detail = seat['extensions'][ext]['detailNormalTexture']
seat_image = g['images'][g['textures'][seat_detail['index']]['source']]
assert seat_image['uri'].endswith('B744_SEAT_FABRIC_NORM.png') and seat_detail['scale'] == .16
png(base / 'texture/B744_SEAT_FABRIC_NORM.png', 1024)
print('OK 15 tekstura 4K dhe 10 materiale me mikrostrukturë')

sounds = ET.parse(base / 'sound/sound.xml').findall('.//Sound[@FileName]')
files = {s.get('FileName') for s in sounds}
assert 'pack' in files
for name in files:
    with wave.open(str(base / 'sound' / (name+'.wav'))) as w:
        assert w.getnframes() and w.getsampwidth() == 2, name
        assert len(w.readframes(w.getnframes())) == w.getnframes()*2*w.getnchannels(), name
engines = [sorted((s.get('FileName'),s.get('ViewPoint','')) for s in sounds if s.get('EngineIndex') == str(i)) for i in range(1,5)]
assert len(engines[0]) == 13 and all(e == engines[0] for e in engines)
assert all(s.get('LocalVar') == 'B744_PACK_FLOW' for s in sounds if s.get('FileName') == 'pack')
print('OK', len(files), 'WAV dhe 13 lidhje për secilin motor')

exterior = json.loads((base / 'model/B744_Exterior.gltf').read_bytes())
gear = next(m for m in exterior['materials'] if m['name'] == 'Exterior_Gear')
detail = gear['extensions'][ext]['detailNormalTexture']
assert exterior['images'][exterior['textures'][detail['index']]['source']]['uri'].endswith('B744_GEAR_RUBBER_NORM.png')
png(base / 'texture/B744_GEAR_RUBBER_NORM.png', 1024)
