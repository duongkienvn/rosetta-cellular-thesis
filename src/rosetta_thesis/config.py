"""Strict public execution settings; local paths and scientific protocol stay separate."""
from dataclasses import dataclass
from pathlib import Path
import tomllib
from .contracts import Authorization, ResourceBudget
from .fingerprints import fingerprint


@dataclass(frozen=True)
class ExecutionConfig:
    protocol_id: str
    protocol_reference_hash: str
    authorization: Authorization
    resources: ResourceBudget


def load_config(path):
    config = tomllib.loads(Path(path).read_text(encoding='utf-8'))
    if set(config) != {'schema','protocol','authorization','resources'} or type(config['schema']) is not int or config['schema'] != 1:
        raise ValueError('Invalid execution configuration schema/keys')
    if config['protocol'] != {'id':'THESIS-0C-v0.1.0', 'status':'ACCEPTED_METHOD_CONTRACT'}:
        raise ValueError('Unknown protocol; amendment needs review')
    auth = Authorization(**config['authorization'])
    budget = ResourceBudget(**config['resources'])
    if auth.status in {'INFRASTRUCTURE_ONLY','NOT_AUTHORIZED'} and budget.max_fits != 0:
        raise ValueError('Fitting not authorized')
    return ExecutionConfig(config['protocol']['id'], fingerprint(config['protocol']), auth, budget)


def validate_local(config):
    if set(config) - {'paths'} or set(config.get('paths', {})) - {'nckh_root','data_root'}:
        raise ValueError('Unknown local configuration keys')
    for value in config.get('paths', {}).values():
        if type(value) is not str or (value and not Path(value).is_absolute()):
            raise ValueError('Local roots must be absolute or unconfigured')
    return config


def load_protocol(path):
    """Load complete method settings for binding; this grants no authorization."""
    import json
    value = json.loads(Path(path).read_text(encoding='utf-8'))
    if value.get('protocol_id') != 'THESIS-0C-v0.1.0' or value.get('version') != '0.1.0':
        raise ValueError('Unknown protocol version')
    if fingerprint(value) != ACCEPTED_PROTOCOL_HASH:
        raise ValueError('Method contract changed; reviewed version required')
    return value


ACCEPTED_PROTOCOL_HASH = '4d4b921d8275fb2f61d8909e7e83559eff8c98708ff452c14325e75aee34bd36'
