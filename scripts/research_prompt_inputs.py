"""Lossless display of repeated holding controls in stock research prompts."""
import json


def trigger_metadata(meta):
    """Keep source-specific evidence and link only identical control objects."""
    trigger = meta.get('research_trigger')
    evidence = trigger.get('evidence') if isinstance(trigger, dict) else None
    if not isinstance(evidence, dict):
        return {'data_pack_meta': meta}
    first_source = {}
    shared = {}
    for source, record in evidence.items():
        controls = record.get('holding_controls') if isinstance(record, dict) else None
        if not isinstance(controls, (dict, list)) or not controls:
            continue
        key = json.dumps(controls, sort_keys=True, ensure_ascii=False, separators=(',', ':'))
        if key in first_source:
            shared[source] = first_source[key]
        else:
            first_source[key] = source
    if not shared:
        return {'data_pack_meta': meta}
    projected = evidence.copy()
    for source in shared:
        projected[source] = evidence[source].copy()
        del projected[source]['holding_controls']
    return dict(data_pack_meta=dict(meta, research_trigger=dict(trigger, evidence=projected)),
                holding_controls_from=shared)
