"""Explicit destination identity contracts; no destination fitting/calibration."""
from dataclasses import dataclass
from .fingerprints import fingerprint,ordered_identity
from .contracts import digest
from .preprocessing import EvaluationError
from .execution_contracts import reviewed_anchor
from .execution import _sign
import hmac,json


def _validate(record):
    fields={'schema','scope','source_science','source_manifest','source_state_hash','source_dataset_hash','source_target_id',
        'destination_dataset_hash','destination_target_id','destination_rows_hash','feature_ids','target_units'}
    if (type(record) is not dict or set(record)!=fields or record['schema']!=1 or record['scope'] not in ('synthetic','research') or
        type(record['target_units']) is not str or not record['target_units'] or
        type(record['source_target_id']) is not str or not record['source_target_id'] or
        record['source_target_id']!=record['destination_target_id']):raise EvaluationError('INVALID_TRANSFER_CONTRACT')
    for k in ('source_science','source_manifest','source_state_hash','source_dataset_hash','destination_dataset_hash','destination_rows_hash'):digest(record[k])
    if record['source_dataset_hash']==record['destination_dataset_hash']:raise EvaluationError('DESTINATION_SOURCE_CONFUSION')
    ordered_identity(record['feature_ids'])


@dataclass(frozen=True)
class TransferPermit:
    record: dict
    proof: str

    def verify(self,sealed,destination,feature_ids):
        if not hmac.compare_digest(self.proof,_sign(self.record)):raise EvaluationError('UNVERIFIED_TRANSFER_CONTRACT')
        r=self.record;_validate(r);destination.verify();context=sealed['state']['context']
        if (tuple(feature_ids)!=destination.features or list(destination.features)!=r['feature_ids'] or
            list(context['feature_ids'])!=r['feature_ids'] or destination.kind!=r['scope'] or
            destination.dataset_hash!=r['destination_dataset_hash'] or ordered_identity(destination.ids)!=r['destination_rows_hash'] or
            destination.target_id!=r['destination_target_id'] or sealed['state']['target_id']!=r['source_target_id'] or
            context['target_id']!=r['source_target_id'] or context['dataset_hash']!=r['source_dataset_hash'] or
            sealed['source_dataset_hash']!=r['source_dataset_hash'] or sealed['science']!=r['source_science'] or
            sealed['manifest_hash']!=r['source_manifest'] or sealed['state']['metadata_hash']!=r['source_state_hash']):
            raise EvaluationError('TRANSFER_IDENTITY_NOT_AUTHORIZED')


def synthetic_transfer_permit(source,sealed,destination,units='synthetic supplied units'):
    source.verify();destination.verify()
    if source.kind!='synthetic' or destination.kind!='synthetic':raise EvaluationError('SYNTHETIC_TRANSFER_ONLY')
    if source.dataset_hash!=sealed['source_dataset_hash']:raise EvaluationError('TRANSFER_SOURCE_IDENTITY_MISMATCH')
    record={'schema':1,'scope':'synthetic','source_science':sealed['science'],'source_manifest':sealed['manifest_hash'],
        'source_state_hash':sealed['state']['metadata_hash'],'source_dataset_hash':source.dataset_hash,'source_target_id':source.target_id,
        'destination_dataset_hash':destination.dataset_hash,'destination_target_id':destination.target_id,
        'destination_rows_hash':ordered_identity(destination.ids),'feature_ids':list(destination.features),'target_units':units}
    _validate(record);permit=TransferPermit(record,_sign(record));permit.verify(sealed,destination,destination.features)
    return permit


def reviewed_transfer_permit(record,approval_id):
    reviewed_anchor(approval_id,'research_transfer',record);_validate(record)
    if record['scope']!='research':raise EvaluationError('REVIEWED_RESEARCH_TRANSFER_REQUIRED')
    record=json.loads(json.dumps(record));return TransferPermit(record,_sign(record))
