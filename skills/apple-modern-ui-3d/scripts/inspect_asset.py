"""Summarize a glTF 2.0 asset without loading external resources or mesh buffers."""
import argparse
import json
import struct
from pathlib import Path


MAX_JSON = 32 * 1024 * 1024


def inspect(path):
    size = path.stat().st_size
    with path.open('rb') as source:
        if path.suffix.lower() == '.glb':
            header = source.read(20)
            if len(header) != 20:
                raise ValueError('Truncated GLB header')
            magic, version, total, length, kind = struct.unpack('<4sIII4s', header)
            if magic != b'glTF' or version != 2 or total != size:
                raise ValueError('Invalid GLB 2.0 header or length')
            if kind != b'JSON' or length % 4 or length > size - 20:
                raise ValueError('Invalid GLB JSON chunk')
        elif path.suffix.lower() == '.gltf':
            length = size
        else:
            raise ValueError('Expected a .glb or .gltf file')
        if length > MAX_JSON:
            raise ValueError('JSON metadata exceeds 32 MiB')
        data = json.loads(source.read(length).decode('utf-8-sig'))
    if not isinstance(data, dict) or not isinstance(data.get('asset'), dict) or data['asset'].get('version') != '2.0':
        raise ValueError('Expected glTF 2.0 metadata')
    result = {'file_bytes': size}
    for key in ('scenes', 'meshes', 'materials', 'textures', 'animations', 'buffers', 'images'):
        items = data.get(key, [])
        if not isinstance(items, list) or not all(isinstance(item, dict) for item in items):
            raise ValueError(f'Invalid {key} array')
        result[key] = len(items)
    result['external_references'] = sum(
        1 for key in ('buffers', 'images') for item in data.get(key, [])
        if isinstance(item.get('uri'), str) and not item['uri'].lower().startswith('data:')
    )
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('asset', type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(inspect(args.asset), indent=2))
    except (OSError, ValueError, RecursionError) as error:
        parser.error(str(error))
