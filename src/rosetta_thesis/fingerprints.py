"""Canonical schema v1: UTF-8 JSON, sorted string keys, ordered arrays, finite numbers."""
import dataclasses
import hashlib
import json


def _plain(value):
    if dataclasses.is_dataclass(value):
        value = dataclasses.asdict(value)
    if isinstance(value, dict):
        if any(type(k) is not str for k in value):
            raise ValueError('Canonical keys must be strings')
        return {k: _plain(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_plain(v) for v in value]
    if value is None or type(value) in (str, bool, int, float):
        return value
    raise ValueError('Unsupported canonical type')


def canonical_bytes(value):
    return json.dumps(_plain(value), sort_keys=True, separators=(',', ':'),
                      ensure_ascii=False, allow_nan=False).encode('utf-8')


def fingerprint(value, *, schema=1):
    if type(schema) is not int or schema < 1:
        raise ValueError('Invalid fingerprint schema')
    return hashlib.sha256(canonical_bytes({'fingerprint_schema': schema, 'value': value})).hexdigest()


def ordered_identity(ids):
    if isinstance(ids, (str, bytes)) or not isinstance(ids, (list, tuple)):
        raise ValueError('Ordered identities required')
    if not ids or any(type(i) is not str or not i.strip() for i in ids) or len(set(ids)) != len(ids):
        raise ValueError('Nonempty unique identities required')
    return fingerprint({'ordered_ids': ids})
