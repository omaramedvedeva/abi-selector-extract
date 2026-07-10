# ABI parsing and selector extraction.
import json
from pathlib import Path

from .keccak import keccak_256

def load_abi(path):
    raw = Path(path).read_text(encoding='utf-8')
    data = json.loads(raw)
    if isinstance(data, dict):
        data = data.get('abi')
    if not isinstance(data, list):
        raise ValueError('ABI file must contain a JSON array or an object with an abi array')
    entries = []
    for entry in data:
        if not isinstance(entry, dict):
            raise ValueError('each ABI entry must be an object')
        entries.append(entry)
    return entries

def canonical_type(param):
    type_name = param.get('type')
    if not isinstance(type_name, str) or not type_name:
        raise ValueError('ABI parameter is missing a type')
    if type_name.startswith('tuple'):
        suffix = type_name[5:]
        components = param.get('components', [])
        if not isinstance(components, list):
            raise ValueError('tuple components must be an array')
        inner = ','.join(canonical_type(component) for component in components)
        return '(' + inner + ')' + suffix
    return type_name

def signature(entry):
    name = entry.get('name')
    if not isinstance(name, str) or not name:
        raise ValueError('ABI entry is missing a name')
    inputs = entry.get('inputs', [])
    if not isinstance(inputs, list):
        raise ValueError('ABI inputs must be an array')
    args = ','.join(canonical_type(param) for param in inputs)
    return name + '(' + args + ')'

def extract(abi):
    rows = []
    seen = set()
    for entry in abi:
        kind = entry.get('type')
        if kind not in {'function', 'event'}:
            continue
        sig = signature(entry)
        digest = keccak_256(sig.encode('ascii'))
        if kind == 'function':
            value = '0x' + digest[:4].hex()
            label = 'selector'
        else:
            value = '0x' + digest.hex()
            label = 'topic'
        key = (kind, value, sig)
        if key in seen:
            continue
        seen.add(key)
        rows.append({'kind': kind, 'name': entry['name'], 'signature': sig, 'hash': value, 'label': label})
    rows.sort(key=lambda row: (row['kind'], row['signature']))
    return rows
