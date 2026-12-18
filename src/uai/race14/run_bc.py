"""Race14 arms B+C runner: simulator v3 + evaluator -> examples/race14/."""
import hashlib
import json
import os
from uai.race14.simulator3 import simulate, render_svg
from uai.race14.evaluator import evaluate

ROOT = os.path.expanduser('~/workspace/uai')


def main():
    proto = open(f'{ROOT}/docs/RACE14_PROTOCOL.md', 'rb').read()
    race13 = json.load(open(f'{ROOT}/examples/race13/results.json'))
    states, inv, meta = simulate(prior=race13.get('prior'))
    ev = evaluate(states, ROOT)
    os.makedirs(f'{ROOT}/examples/race14', exist_ok=True)
    render_svg(states, f'{ROOT}/examples/race14/state_diagnostic.svg')
    json.dump({'meta': meta, 'invariants': inv, 'states': states},
              open(f'{ROOT}/examples/race14/simulator_state.json', 'w'))
    results = {
        'protocol_sha256': hashlib.sha256(proto).hexdigest(),
        'arms': 'B+C only (arm A separate)',
        'simulator': {'meta': meta, 'invariants': inv},
        'evaluator': ev,
        'bars': {
            'B7_simulator_invariants': 'PASS' if inv['all_pass'] else 'FAIL',
            'B8_true_gt_shuffled_mean':
                'PASS' if ev['B8_true_gt_shuffled_mean'] else 'FAIL'},
        'claims_bound': 'state diagnostic only, not art; no likeness/pro/'
                        'general claim; phone fps UNKNOWN',
    }
    json.dump(results, open(f'{ROOT}/examples/race14/results_bc.json', 'w'),
              indent=1)
    print(json.dumps({'bars': results['bars'], 'invariants': inv,
                      'true_mean': ev['true_mean_score'],
                      'shuffled_mean': ev['shuffled_mean_score'],
                      'acts': {a: (v['score'],
                                   v['controls']['shuffled']['mean'],
                                   v['controls'].get('reversed', {}),
                                   v['controls'].get('constant_spacing', {}),
                                   v['controls'].get('noisy', {}))
                               for a, v in ev['acts'].items()},
                      'cmu_windows': ev['grammar_sources']['cmu']['windows'],
                      'avatar_windows':
                          ev['grammar_sources']['avatar']['windows']},
                     indent=1))


if __name__ == '__main__':
    main()
