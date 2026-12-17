#!/usr/bin/env python3
"""Render one template with canonical rules and explicit local JSON context. No API."""
from pathlib import Path
import argparse
import hashlib
import importlib.util
import re
import sys

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from raes_core.io import load_json, loads, pretty_json, write_new

READER_KEYS = {"ABSTRACT_READER_RULES_JSON": "abstract", "FULL_TEXT_READER_RULES_JSON": "full_text"}


def reader_rules(audit, mode, eligibility, draft):
    """Only project the fields the indicated screening reader needs."""
    if isinstance(audit, str):
        audit = loads(audit)
    if not isinstance(audit, dict) or audit.get("schema_version") != "raes-screening-audit/1":
        raise ValueError("Supply the screening audit codebook in AUDIT_CODEBOOK_JSON")
    if not draft and audit["canonical_eligibility"]["sha256"] != hashlib.sha256(eligibility).hexdigest():
        raise ValueError("Screening audit eligibility hash mismatch")
    task = audit["modes"][mode]
    rule = "retain_rule" if mode == "abstract" else "not_established_rule"
    visible = {key: task[key] for key in ("response", "decision_values", rule)}
    visible["reason_codes"] = audit["reason_codes"]
    contract = audit["evidence_contract"]
    visible["evidence_contract"] = {k: contract[k] for k in ("source_id", "locator", "quote")}
    if not (isinstance(visible[rule], str) and visible[rule].strip()
            and all(isinstance(visible[k], list) and visible[k] and all(isinstance(t, str) for t in visible[k])
                    for k in ("response", "decision_values"))
            and all(isinstance(visible[k], dict) and visible[k]
                    and all(isinstance(t, str) for t in visible[k].values())
                    for k in ("reason_codes", "evidence_contract"))):
        raise ValueError("Invalid reader rules. Use text rules, codes, evidence fields and lists of labels.")
    result = pretty_json(visible)
    if not draft and "{{" in result:
        raise ValueError("Unresolved screening reader rules")
    return result


def check_definitions(cb):
    """Check the template's nested items before rendering production instructions."""
    def filled(value):
        return isinstance(value, str) and bool(value.strip())

    for name, fields in (("worked_cases", ("id", "description")),
                         ("outcome_map", ("source_measure", "canonical_outcome", "direction", "scale_rule"))):
        for i, item in enumerate(cb[name]):
            if not isinstance(item, dict) or any(not filled(item.get(k)) for k in fields):
                raise ValueError(f"Invalid {name}[{i}]. Expected text for {', '.join(fields)}")
    if not all(filled(item) for item in cb["source_precedence"]):
        raise ValueError("Each source_precedence entry needs a source or a rule")


def production_rules(cb):
    """Both S9 readers get the same production rules without the worked answers."""
    rules = {key: value for key, value in cb.items() if key != 'worked_cases'}
    rules['variables'] = [{k: v for k, v in item.items() if k not in ('example', 'counterexample')}
                          for item in cb['variables']]
    return pretty_json(rules)


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    inputs = p.add_mutually_exclusive_group(required=True)
    inputs.add_argument('--codebook', type=Path, help='Production codebook')
    inputs.add_argument('--eligibility', type=Path, help='S5 screening before the production codebook exists')
    p.add_argument('--template', type=Path, required=True)
    p.add_argument('--context', type=Path, required=True, help='JSON object with the inputs to this template')
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--draft', action='store_true', help='Allow authoring placeholders in a draft')
    a = p.parse_args()
    try:
        spec = importlib.util.spec_from_file_location('checker', ROOT/'skills/raes/scripts/check_codebook.py')
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        context = load_json(a.context)
        if not isinstance(context, dict):
            raise ValueError('Context must be an object')
        reserved = {'CODEBOOK_JSON', 'ELIGIBILITY_JSON', 'EXECUTOR_COLUMNS_JSON', 'PRODUCTION_RULES_JSON', *READER_KEYS}
        if reserved & set(context):
            raise ValueError('Context cannot override canonical codebook, eligibility or columns or reader rules')
        template = a.template.read_text(encoding='utf-8')
        keys = set(re.findall(r'\{\{([A-Z][A-Z0-9_]*)\}\}', template))
        readers = keys.intersection(READER_KEYS)
        # Also protect earlier copies of the S5 templates.
        legacy = {'AUDIT_CODEBOOK_JSON', 'RECORD_ID', 'TITLE'} <= keys
        values = {k: v if isinstance(v, str) else pretty_json(v) for k, v in context.items()}
        if a.eligibility:
            if not (readers or legacy):
                raise ValueError("--eligibility is for screening reader templates")
            report = mod.check_eligibility(a.eligibility, ready=not a.draft)
            eligibility = a.eligibility.read_bytes()
        else:
            report = mod.check(a.codebook, ready=not a.draft)
            if not report['checks_passed']:
                raise ValueError('Codebook checks failed: ' + pretty_json(report))
            cb = load_json(a.codebook)
            if not a.draft and not (readers or legacy):
                check_definitions(cb)
            eligibility = (a.codebook.parent / cb['eligibility']['file']).read_bytes()
            values.update(CODEBOOK_JSON=a.codebook.read_bytes().decode('utf-8'),
                          EXECUTOR_COLUMNS_JSON=pretty_json([v['name'] for v in cb['variables'] if v['owner']=='executor']))
            if 'PRODUCTION_RULES_JSON' in keys or {'TARGET_ROWS_JSON', 'AUDIT_CODEBOOK_JSON'} <= keys:
                values['PRODUCTION_RULES_JSON'] = production_rules(cb)
                values['CODEBOOK_JSON'] = values['PRODUCTION_RULES_JSON']
        if not report['checks_passed']:
            raise ValueError('Eligibility checks failed: ' + pretty_json(report))
        values['ELIGIBILITY_JSON'] = eligibility.decode('utf-8')
        if readers or legacy:
            if len(readers) + int(legacy) != 1:
                raise ValueError('Use one screening reader per prompt')
            key = 'AUDIT_CODEBOOK_JSON' if legacy else next(iter(readers))
            mode = READER_KEYS.get(key, 'abstract' if 'ABSTRACT_OR_NULL' in keys else 'full_text')
            allowed = {key, 'ELIGIBILITY_JSON', 'RECORD_ID', 'TITLE'}
            if mode == 'abstract':
                allowed.add('ABSTRACT_OR_NULL')
            if keys != allowed:
                raise ValueError('Unexpected or missing screening reader fields')
            values[key] = reader_rules(context.get('AUDIT_CODEBOOK_JSON'), mode, eligibility, a.draft)
        if keys - set(values):
            raise ValueError('Missing context keys: ' + ', '.join(sorted(keys - set(values))))
        result = re.sub(r'\{\{([A-Z][A-Z0-9_]*)\}\}', lambda m: values[m[1]], template)
        write_new(a.output, result)
    except (OSError, ValueError, TypeError, KeyError) as exc:
        print(f'ERROR: {exc}', file=sys.stderr)
        return 1
    print('Rendered locally: ' + str(a.output))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
