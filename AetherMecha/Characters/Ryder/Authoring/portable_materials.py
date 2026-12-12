"""Write standard metallic/roughness PBR directly into the VRM 0 binary.
The Blender 5.3 glTF material helper used by this VRM 0 exporter skips PBR
images. Preserve the add-on's mesh, morphs, bind poses, springs and thumbnail.
"""
from pathlib import Path
import struct, json

ROOT = Path(__file__).resolve().parents[1]


def embed(path):
    raw = path.read_bytes()
    length = struct.unpack_from('<I', raw, 12)[0]
    g = json.loads(raw[20:20 + length])
    chunk_len, kind = struct.unpack_from('<I4s', raw, 20 + length)
    assert kind == b'BIN\0'
    buf = bytearray(raw[28 + length:28 + length + g['buffers'][0]['byteLength']])
    desc = json.loads((ROOT / 'Textures/Materials.json').read_text())
    g.setdefault('images',[]);g.setdefault('textures',[]);g.setdefault('samplers',[{}])
    cache = {}

    def texture(label):
        if label not in cache:
            imgname = 'Ryder_Texture_' + label
            for ti, tex in enumerate(g['textures']):
                if g['images'][tex['source']].get('name') == imgname:
                    cache[label] = ti
                    return {'index': ti}
            data = (ROOT / 'Textures' / (label + '.png')).read_bytes()
            buf.extend(b'\0' * (-len(buf) % 4))
            view = len(g['bufferViews'])
            g['bufferViews'].append(dict(buffer=0, byteOffset=len(buf), byteLength=len(data)))
            buf.extend(data)
            image = len(g['images'])
            g['images'].append(dict(bufferView=view, mimeType='image/png', name=imgname))
            cache[label] = len(g['textures'])
            g['textures'].append(dict(source=image, sampler=0))
        return {'index': cache[label]}

    for i, m in enumerate(g['materials']):
        d = desc[m['name'].removeprefix('Ryder_')]
        p = {
            'metallicFactor': d['metal'],
            'roughnessFactor': d['rough'],
            'baseColorFactor': d['color'] + [1.]
        }
        m['pbrMetallicRoughness'] = p
        if 'opacity' in d:
            m['alphaMode']='BLEND'
            p['baseColorFactor'][-1]=d['opacity']
        m['doubleSided'] = True
        if d.get('em'):
            m['emissiveTexture']=texture(d['em']);m['emissiveFactor']=[1.,1.,1.]
        if d['texture']: p['baseColorTexture'] = texture(d['texture'])
        if d['alpha']: m.update(alphaMode='MASK', alphaCutoff=.40)
        if d.get('normal'):
            m['normalTexture'] = dict(**texture(d['normal']), scale=.62)
        m.setdefault('extensions', {})['KHR_materials_specular'] = {
            'specularFactor': min(1., d['spec'] * 2)
        }
        if 'KHR_materials_specular' not in g['extensionsUsed']:
            g['extensionsUsed'].append('KHR_materials_specular')
        assert g['extensions']['VRM']['materialProperties'][i]['shader'] == 'VRM_USE_GLTFSHADER'
    g['buffers'][0]['byteLength'] = len(buf)
    buf.extend(b'\0' * (-len(buf) % 4))
    doc = json.dumps(g, ensure_ascii=False, separators=(',', ':')).encode()
    doc += b' ' * (-len(doc) % 4)
    result = struct.pack('<4sII', b'glTF', 2, 28 + len(doc) + len(buf)) + struct.pack(
        '<I4s', len(doc), b'JSON') + doc + struct.pack('<I4s', len(buf), b'BIN\0') + buf
    tmp = path.with_suffix('.vrm.tmp')
    tmp.write_bytes(result)
    tmp.replace(path)


if __name__ == '__main__': embed(ROOT / 'Exports/Ryder.vrm')
