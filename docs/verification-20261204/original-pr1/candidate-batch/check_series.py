#!/usr/bin/env python3
"""Verify all 13 archived batches and count repeated prerequisites only once."""
import argparse
from collections import Counter, defaultdict
import gzip
import json
from pathlib import Path
import re
import sys
from zipfile import ZipFile

sys.dont_write_bytecode = True
from check_archived_batch import check_archive
from compare_cache import COMPARATOR, MIT, PUBLIC, TOOLCHAIN
from verify_artifact import SHA256, check, decode, digest

HERE = Path(__file__).resolve().parent
ORDER = '982d263f509de71de9b308275b671b832faea80c02f45a2f6ffa4bada095d337'
ALLOWED = {'propext', 'Classical.choice', 'Quot.sound'}
DIFFS = ('baseline_only_names', 'candidate_only_names', 'raw_type_different',
         'bound_name_hygiene_erased_type_different', 'universe_parameters_different',
         'theorem_status_different', 'raw_value_expr_different', 'constant_info_kind_different',
         'baseline_missing_axiom_records', 'candidate_missing_axiom_records', 'exported_axioms_different')


def check_comparison(row, name, record):
    check(row['module'] == name and row['changed'] is record['changed']
          and row['candidate_olean'] == record['facets']['olean']['sha256'], name + ' candidate identity')
    for field in ('baseline_olean', 'mit_olean', 'baseline_ltar_sha256'):
        check(re.fullmatch(SHA256, row[field]), name + ' ' + field)
    c = row['comparison']
    check(all(c[key] == [] for key in DIFFS), name + ' declaration difference or missing axiom entry')
    count = c['candidate_count']
    check(type(count) is int and count == c['baseline_count'] == len(c['exported_axiom_records'])
          and 0 <= c['declarations_with_values_on_both_sides'] <= count, name + ' declaration counts')
    for a in c['exported_axiom_records']:
        check(a['name'] and isinstance(a['candidate'], list) and a['baseline'] == a['candidate']
              and set(a['candidate']) <= ALLOWED, name + ' exported axioms')


def rollup(leantar=None):
    seen, edits, jobs, rows = {}, [], set(), []
    native_keys, oleans = defaultdict(set), defaultdict(set)
    totals = Counter()
    for i in range(13):
        batch = f'{i:04}'
        manifest = HERE / (f'batch-{batch}.json' if i else 'batch.json')
        folder = HERE / ('evidence-' + batch)
        plan = decode(manifest.read_bytes())
        check(plan['population'] == 1570 and plan['ordered_population_sha256'] == ORDER
              and plan['start'] == i * 128 == len(edits)
              and plan['next_start'] == min((i + 1) * 128, 1570), 'window ' + batch)
        edits.extend(plan['targets'])
        report = check_archive(manifest, folder, leantar)
        archive = decode((folder/'archive.json').read_bytes())
        check(archive['job_id'] not in jobs, 'duplicate job')
        jobs.add(archive['job_id'])
        data = gzip.decompress((folder/'interfaces.jsonl.gz').read_bytes())
        comparisons = iter(map(decode, data.splitlines()))
        added, declarations = 0, 0
        for path in sorted(folder.glob('checkpoint-*.zip')):
            with ZipFile(path) as src:
                records = decode(src.read('products.json'))
            for n, record in sorted(records.items()):
                row = next(comparisons, None)
                check(row and row['checkpoint'] == path.stem, 'missing or reordered comparison')
                check_comparison(row, n, record)
                native_keys[n].add(record['depHash'])
                oleans[n].add(row['candidate_olean'])
                # Paths and serialization can vary. Compare declaration records for every occurrence.
                identity = (plan['modules'][n], row['baseline_ltar_sha256'], row['baseline_olean'],
                            row['mit_olean'], row['changed'], row['comparison'])
                if n in seen:
                    check(seen[n] == identity and not row['changed'], 'inconsistent repeated module ' + n)
                    continue
                seen[n] = identity
                added += 1
                comp = row['comparison']
                declarations += comp['candidate_count']
                totals['declarations'] += comp['candidate_count']
                totals['value_pairs'] += comp['declarations_with_values_on_both_sides']
                totals['edited_declarations'] += comp['candidate_count'] if row['changed'] else 0
                totals['baseline_olean_matches_mit'] += row['baseline_olean'] == row['mit_olean']
                totals['first_candidate_olean_matches_baseline'] += row['baseline_olean'] == row['candidate_olean']
                totals['first_candidate_olean_matches_mit'] += row['candidate_olean'] == row['mit_olean']
        check(next(comparisons, None) is None, 'surplus comparison')
        for k in ('changed_targets', 'built_events', 'unpacked_events', 'checkpoints', 'logs', 'trace_rows'):
            totals[k] += report[k]
        totals['checked_facets'] += report['trace_rows'] * 3
        totals['uncompressed_log_bytes'] += archive['log_bytes']
        rows.append(dict(batch=batch, offset=plan['start'], targets=len(plan['targets']),
                         built=report['built_events'], restored=report['unpacked_events'],
                         new_modules=added, new_declarations=declarations,
                         comparisons_sha256=digest(data), archive_sha256=archive['artifact_sha256']))
    check(len(edits) == len(set(edits)) == totals['changed_targets'] == 1570
          and digest(('\n'.join(edits)+'\n').encode()) == ORDER, 'target order')
    check(set(edits) == {n for n, v in seen.items() if v[4]}, 'edited module set')
    totals['unique_modules'] = len(seen)
    totals['unique_prerequisites'] = len(seen) - len(edits)
    totals['modules_with_multiple_dep_hashes'] = sum(len(v) > 1 for v in native_keys.values())
    totals['modules_with_multiple_olean_digests'] = sum(len(v) > 1 for v in oleans.values())
    return dict(ordered_population_sha256=ORDER, lean=TOOLCHAIN, comparator_sha256=COMPARATOR,
                cache_index_sha256=PUBLIC, mit_index_sha256=MIT, totals=dict(totals), batches=rows)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--leantar', type=Path, help='also unpack every archived candidate product')
    parser.add_argument('--check', type=Path, help='match a recorded summary instead of printing JSON')
    args = parser.parse_args()
    summary = rollup(args.leantar)
    if args.check:
        check(summary == decode(args.check.read_bytes()), 'recorded totals or digests differ')
        print(json.dumps(summary['totals'], sort_keys=True))
    else:
        print(json.dumps(summary, indent=2))
