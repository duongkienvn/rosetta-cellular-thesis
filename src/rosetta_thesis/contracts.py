"""Independent metadata contracts only; no data preparation or model implementations."""
from dataclasses import dataclass, fields
from typing import Literal, get_args, get_origin, get_type_hints
import re

SCHEMA = 1


def identity(value):
    if type(value) is not str or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,127}', value):
        raise ValueError('Invalid portable identity')
    return value


def digest(value):
    if type(value) is not str or not re.fullmatch('[0-9a-f]{64}', value):
        raise ValueError('Expected SHA256 digest')
    return value


def _matches(value, annotation):
    origin, args = get_origin(annotation), get_args(annotation)
    if origin is Literal:
        return value in args and type(value) is type(args[0])
    if origin is tuple:
        return type(value) is tuple and all(_matches(v, args[0]) for v in value)
    if origin is dict:
        return type(value) is dict and all(_matches(k, args[0]) and _matches(v, args[1]) for k,v in value.items())
    return type(value) is annotation


class Contract:
    def __post_init__(self):
        for name, annotation in get_type_hints(type(self)).items():
            if not _matches(getattr(self, name), annotation):
                raise ValueError(f'Invalid contract field: {name}')
        if self.schema != SCHEMA:
            raise ValueError('Incompatible contract schema')
        for field in fields(self):
            v = getattr(self, field.name)
            if field.name.endswith('_id'):
                identity(v)
            if field.name.endswith('_hash'):
                digest(v)
        self.validate()

    def validate(self):
        pass


@dataclass(frozen=True)
class Metadata(Contract):
    status: Literal['VERIFIED', 'UNKNOWN', 'NOT_VERIFIED', 'NOT_MATERIALIZED']
    value: str
    evidence: str
    schema: int = SCHEMA

    def validate(self):
        if not self.evidence.strip() or (self.status == 'VERIFIED' and not self.value.strip()):
            raise ValueError('Explicit evidence/reason required')
        if self.status != 'VERIFIED' and self.value:
            raise ValueError('Unverified value must remain empty; explain in evidence')


@dataclass(frozen=True)
class DatasetContract(Contract):
    dataset_id: str
    modality: Literal['CP', 'GE']
    perturbation: Literal['genetic', 'compound', 'mixed', 'UNKNOWN']
    treatment_identity: Metadata
    perturbation_group_identity: Metadata
    feature_probe_identity: Metadata
    input_lineage: Metadata
    qc_policy: Metadata
    normalization: Metadata
    measurement_time: Metadata
    target_units: Metadata
    control_policy: Metadata
    missingness_nonfinite_policy: Metadata
    data_fingerprint: Metadata
    schema: int = SCHEMA


@dataclass(frozen=True)
class TargetContract(Contract):
    target_id: str
    probe_identity: Metadata
    units: Metadata
    panel_identity: Metadata
    origin: Literal['synthetic', 'diagnostic', 'locked_core', 'expansion', 'NOT_MATERIALIZED']
    schema: int = SCHEMA


@dataclass(frozen=True)
class ResourceBudget(Contract):
    max_fits: int
    max_seconds: int
    max_bytes: int
    workers: int
    threads: int
    schema: int = SCHEMA

    def validate(self):
        if min(self.max_fits, self.max_seconds, self.max_bytes) < 0 or min(self.workers, self.threads) < 1:
            raise ValueError('Invalid resource budget')


@dataclass(frozen=True)
class Authorization(Contract):
    status: Literal['NOT_AUTHORIZED', 'INFRASTRUCTURE_ONLY', 'SMOKE', 'PILOT', 'FULL_SCALE']
    approval_reference: str
    schema: int = SCHEMA

    def validate(self):
        if self.status != 'NOT_AUTHORIZED' and not self.approval_reference.strip():
            raise ValueError('Explicit execution approval reference required')


@dataclass(frozen=True)
class ModelContract(Contract):
    model_id: Literal['Lasso', 'Ridge', 'ElasticNet']
    objective: str
    alpha_mapping: Literal['alpha=lambda', 'alpha=n_fitting*lambda']
    settings_hash: str
    schema: int = SCHEMA

    def validate(self):
        required = 'alpha=n_fitting*lambda' if self.model_id == 'Ridge' else 'alpha=lambda'
        if not self.objective.strip() or self.alpha_mapping != required:
            raise ValueError('Canonical model-specific alpha mapping required')


@dataclass(frozen=True)
class BootstrapPolicy(Contract):
    draws: int
    seed: int
    resampling_unit: Literal['perturbation_group']
    fixed_paired_targets: Literal[True]
    undefined_required_metric: Literal['undefined_draw_no_redraw']
    schema: int = SCHEMA

    def validate(self):
        if self.draws != 2000 or self.seed != 20261221:
            raise ValueError('Accepted v0.1.0 bootstrap constants required')


@dataclass(frozen=True)
class ExperimentContract(Contract):
    experiment_id: str
    protocol_version: str
    datasets: tuple[DatasetContract, ...]
    evaluation_level: Literal['treatment', 'perturbation_group', 'external']
    representation_arm: Literal['P0', 'P1', 'P2']
    model: ModelContract
    target_panel: Metadata
    split_identity: Metadata
    preprocessing_hash: str
    seeds: dict[str, int]
    environment_identity: Metadata
    code_hash: str
    resource_budget: ResourceBudget
    authorization: Authorization
    bootstrap: BootstrapPolicy
    scale_gate: Metadata
    schema: int = SCHEMA

    def validate(self):
        if not self.datasets or self.protocol_version != 'THESIS-0C-v0.1.0' or not self.seeds:
            raise ValueError('Dataset, accepted protocol and seeds required')
        if self.authorization.status in {'NOT_AUTHORIZED', 'INFRASTRUCTURE_ONLY'} and self.resource_budget.max_fits != 0:
            raise ValueError('Protocol approval does not authorize fitting')


@dataclass(frozen=True)
class RunIdentity(Contract):
    run_id: str
    job_id: str
    experiment_id: str
    scientific_hash: str
    schema: int = SCHEMA


@dataclass(frozen=True)
class ScientificBinding(Contract):
    """Every digest is required for materialized resume; placeholders are rejected."""
    dataset_hash: str
    manifest_hash: str
    samples_hash: str
    features_hash: str
    targets_hash: str
    folds_hash: str
    protocol_hash: str
    model_hash: str
    preprocessing_hash: str
    seeds_hash: str
    code_hash: str
    environment_hash: str
    schema: int = SCHEMA


@dataclass(frozen=True)
class ArtifactProvenance(Contract):
    artifact_id: str
    run: RunIdentity
    binding: ScientificBinding
    content_hash: str
    lineage: tuple[str, ...]
    schema: int = SCHEMA


@dataclass(frozen=True)
class FailureRecord(Contract):
    reason_id: str
    detail: str
    warnings: tuple[str, ...]
    schema: int = SCHEMA

    def validate(self):
        if not self.detail.strip():
            raise ValueError('Failure detail required; keep private paths out')


@dataclass(frozen=True)
class ResultContract(Contract):
    run: RunIdentity
    status: Literal['attempted', 'completed', 'interrupted', 'failed', 'blocked']
    expected_rows: int
    expected_targets: int
    expected_folds: int
    valid_rows: int
    valid_targets: int
    valid_folds: int
    exact_once_coverage: bool
    alignment_hash: str
    warnings: tuple[str, ...]
    failures: tuple[FailureRecord, ...]
    artifact_hashes: tuple[str, ...]
    completion_requirements: tuple[str, ...]
    schema: int = SCHEMA

    def validate(self):
        expected = (self.expected_rows, self.expected_targets, self.expected_folds)
        observed = (self.valid_rows, self.valid_targets, self.valid_folds)
        if min(expected) < 1 or any(n < 0 or n > e for n,e in zip(observed,expected)):
            raise ValueError('Invalid fixed evaluation denominators')
        for h in self.artifact_hashes:
            digest(h)
        if not self.completion_requirements:
            raise ValueError('Explicit completion requirements required')
        if self.status == 'completed' and (observed != expected or not self.exact_once_coverage or not self.artifact_hashes):
            raise ValueError('Incomplete OOF cannot be complete benchmark')
        if self.status in {'failed', 'blocked', 'interrupted'} and not self.failures:
            raise ValueError('Explicit failure/interruption reason required')


@dataclass(frozen=True)
class ModelStateMetadata(Contract):
    state_id: str
    kind: Literal['outer_estimator', 'source_final_estimator', 'result_only']
    target: TargetContract
    binding: ScientificBinding
    training_identity_hash: str
    heldout_identity_hash: str
    feature_order_hash: str
    transforms_hash: str
    numeric_state: Metadata
    reconstruction: Metadata
    optimizer_resume: Literal[False]
    schema: int = SCHEMA
