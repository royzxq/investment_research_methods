"""Exercise the trusted compiler and untrusted report paths independently."""
from unittest import TestCase

from scripts import research_consistency as checks
from scripts import research_control_review as review


def risk(**changes):
    return dict(dict(id='R6', action='freeze', status='blocking', scope=['entry', 'add'],
                     reason='原敞口未核实', release_conditions=['同口径复评'], lifecycle='persistent'), **changes)


def draft(row, mode='continue', ref='baseline'):
    item = dict(mode=mode, observation='本轮仍缺同口径敞口表。')
    if ref is not None:
        item['ref'] = ref
    return dict(constraints=[row], control_review={row['id']: item})


class ReviewTest(TestCase):
    def setUp(self):
        self.catalog = dict(baseline={'R6': risk()}, prior_ids=['R6'], peers={})

    def test_continue_freezes_original_claim_but_records_each_new_observation(self):
        old = self.catalog['baseline']['R6']
        old['clearance'] = dict(evidence=['旧复核'], covers=['f'*64])
        for i in range(100):
            data = draft({'id': 'R6'})
            items = data['control_review']
            items['R6']['observation'] = f'第{i}轮复核 --> 未披露'
            block = review.assemble(data, self.catalog)
            self.assertEqual(data, dict(constraints=[risk()]))
            self.assertEqual(block.count('-->'), 1)
            self.assertIn('\n```json\n', block)
            self.assertEqual(review.validate('报告\n\n'+block, data, self.catalog), items)
            self.assertEqual(checks.constraint_claim_sha256(data['constraints'][0]),
                             checks.constraint_claim_sha256(old))
        self.assertIn('clearance', old)

    def test_must_submit_exact_stub_and_restore_exact_rule(self):
        data = draft(dict(id='R6'))
        block = review.assemble(data, self.catalog)
        for patch in [dict(id='other'), dict(reason='改写'), dict(scope=['entry']),
                      dict(status='unknown'), dict(release_conditions=['隔天即可解除']),
                      dict(claims=['a'*64]), dict(clearance={'evidence':['copied']})]:
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                review.assemble(draft(dict({'id':'R6'}, **patch)), self.catalog)
            with self.assertRaises(ValueError):
                review.validate(block, dict(constraints=[risk(**patch)]), self.catalog)

    def test_new_changed_reassert_and_no_fake_changes(self):
        for mode, row in [('new', risk(id='R7')), ('changed', risk(reason='新披露敞口翻倍')),
                          ('changed', risk(status='unknown')), ('reassert', risk())]:
            catalog = self.catalog if mode != 'new' else dict(baseline={}, peers={}, prior_ids=[])
            data = draft(row, mode, None)
            block = review.assemble(data, catalog)
            self.assertEqual(review.validate(block, data, catalog)[row['id']]['mode'], mode)
        for data in [draft(risk(), 'new', None), draft(risk(), 'changed', None),
                     draft(risk(clearance=dict(evidence=['new'])), 'changed', None),
                     draft(risk(reason='新风险', claims=['a'*64]), 'changed', None),
                     draft(risk(reason='新风险', scope=['entry']), 'changed', None),
                     draft(risk(reason='新风险', action='eligibility'), 'changed', None),
                     draft(risk(), 'changed'), draft(risk(), 'invalid', None),
                     dict(constraints=[], control_review={})]:
            with self.subTest(data=data), self.assertRaises(ValueError):
                review.assemble(data, self.catalog)

    def test_d5_needs_current_evidence_and_same_stage(self):
        old = risk(id='D5_DEEPENING_ADD_PAUSE', clearance=dict(stage='deepening', evidence=['old']))
        catalog = dict(self.catalog, baseline={old['id']:old}, prior_ids=[old['id']])
        for proof in [{}, {'clearance':dict(stage='waiting_review', evidence=['new'])},
                      {'clearance':dict(stage='deepening', evidence=[])},
                      {'clearance':dict(stage='deepening', evidence=['new'], covers=['e'*64])}]:
            with self.assertRaises(ValueError):
                review.assemble(draft(dict(id=old['id'], **proof)), catalog)
        data = draft(dict(id=old['id'], clearance=dict(stage='deepening', evidence=['new'])))
        text = review.assemble(data, catalog)
        self.assertEqual(data['constraints'][0]['clearance']['evidence'], ['new'])
        review.validate(text, data, catalog)

    def test_release_must_cover_previous_claim_with_evidence(self):
        claim = checks.constraint_claim_sha256(risk())
        for mode in ('clear', 'not_applicable'):
            proof = dict(evidence=['公告'], covers=[claim])
            for invalid in [dict(evidence=['公告']), dict(proof, covers=['b'*64]), dict(proof, evidence=[])]:
                with self.assertRaises(ValueError):
                    review.assemble(draft(risk(status=mode, clearance=invalid), mode, None), self.catalog)
            data = draft(risk(status=mode, clearance=proof), mode, None)
            review.validate(review.assemble(data, self.catalog), data, self.catalog)

    def test_peer_is_exact_full_vote_and_cannot_change_identity(self):
        peer = risk(reason='同轮新增证据', clearance=dict(evidence=['本轮复核']))
        catalog = dict(self.catalog, peers={'peer-1': peer})
        data = draft(dict(id='R6'), ref='peer-1')
        text = review.assemble(data, catalog)
        self.assertEqual(data['constraints'], [peer])
        review.validate(text, data, catalog)
        with self.assertRaises(ValueError):
            review.validate(text, data, self.catalog)
        review.validate(text, data, self.catalog, verified_peers=True)
        for ref in ['peer-0', 'peer-2', 'producer', 'a'*64]:
            with self.assertRaises(ValueError):
                review.assemble(draft(dict(id='R6'), ref=ref), catalog)
        data['constraints'][0]['reason'] = '伪造'
        with self.assertRaises(ValueError):
            review.validate(text, data, catalog)
        with self.assertRaises(ValueError):
            review.assemble(draft(dict(id='R6'), ref='peer-1'),
                            dict(self.catalog, peers={'peer-1':risk(id='R7')}))

    def test_peer_and_baseline_cannot_downgrade_or_redirect_references(self):
        for ref, peers in [(' ', {}), ('peer-2', {'peer-2': risk(status='clear')}),
                           ('peer-3', {'peer-3': risk(action='eligibility')}),
                           ('peer-4', {'peer-4': risk(scope=['entry'])})]:
            with self.subTest(ref=ref), self.assertRaises(ValueError):
                review.assemble(draft(dict(id='R6'), ref=ref), dict(self.catalog, peers=peers))
        data = draft(dict(id='R6'))
        text = review.assemble(data, self.catalog)
        for catalog in [None, dict(self.catalog, baseline={}), dict(self.catalog, baseline={'R6':risk(id='R7')})]:
            with self.assertRaises(ValueError):
                review.validate(text, data, catalog, verified_peers=True)

    def test_coverage_and_scope_are_rechecked_even_without_reusable_template(self):
        claim = checks.constraint_claim_sha256(risk())
        rows = [dict(id='R6', scope=scope, status='blocking', action='freeze', stage=None,
                     claims=[claim, 'c'*64], covered=[claim] if scope == 'add' else [])
                for scope in ('add', 'entry')]
        catalog = dict(self.catalog, baseline={}, obligations=rows, peers={'peer-1':risk()})
        for data in [draft(risk(), 'changed', None), draft(dict(id='R6'), ref='peer-1'),
                     draft(risk(scope=['add']), 'reassert', None),
                     draft(risk(status='clear', clearance=dict(evidence=['公告'], covers=['b'*64])), 'clear', None)]:
            with self.subTest(data=data), self.assertRaises(ValueError):
                review.assemble(data, catalog)
        for data in [draft(risk(), 'reassert', None), draft(risk(reason='新风险'), 'changed', None)]:
            review.validate(review.assemble(data, catalog), data, catalog)
        row = draft(dict(id='R6'))
        text = review.assemble(row, self.catalog)
        with self.assertRaises(ValueError):
            review.validate(text, row, dict(self.catalog, obligations=rows))
        rows[0]['covered'] = []
        rows[0]['claims'] = ['a'*64]
        with self.assertRaises(ValueError):
            review.validate(text, row, dict(self.catalog, obligations=rows))
        # An aggregate can be stricter than this author's own historical opinion.
        rows[0]['action'] = 'reject'
        review.assemble(draft(risk(reason='新风险'), 'changed', None), catalog)

    def test_no_downgrade_or_ambiguous_disposition(self):
        data = draft(dict(id='R6'))
        block = review.assemble(data, self.catalog)
        self.assertIsNone(review.validate('旧版', data, None))
        self.assertEqual(review.assemble(data, None), '')
        with self.assertRaises(ValueError):
            review.validate(block, data, None)
        for invalid in ['', block+block, block.replace('"mode"', '"mode":"new","mode"'),
                        block.replace('"continue"', '"changed"'), block.replace('baseline', 'unknown')]:
            with self.assertRaises(ValueError):
                review.validate(invalid, data, self.catalog)
        for item in [None, {}, dict(mode='continue', observation=' ', ref='baseline'),
                     dict(mode='continue', observation='新证据', ref='baseline', claims=['f'*64])]:
            with self.assertRaises(ValueError):
                review.assemble(dict(constraints=[dict(id='R6')], control_review={'R6':item}), self.catalog)


class GroupedEvidenceTest(TestCase):
    def setUp(self):
        self.ident = 'R6_CPI_20261014'
        rules = [risk(id=self.ident, reason=f'观察{i}', release_conditions=['共同条件' if i < 7 else f'条件{i}'])
                 for i in range(9)]
        self.claims = [checks.constraint_claim_sha256(row) for row in rules]
        self.covers = self.claims[:6] + self.claims[8:]
        self.rows = [dict(id=self.ident, scope=scope, status='blocking', action='freeze',
                          stage=None, claims=self.claims, covered=[], review_groups=dict(
                              conflict=True, positions=[list(range(1, 8)), [8], [9]]))
                     for scope in ('entry', 'add')]
        self.catalog = dict(prior_ids=[self.ident], baseline={self.ident:rules[0]}, require_r6_evidence=True,
                            obligations=self.rows, peers={})

    def release(self, mode='clear'):
        row = risk(id=self.ident, status=mode, clearance=dict(evidence=['本轮公告'], covers=list(self.covers)))
        data = draft(row, mode, None)
        data['control_review'][self.ident]['evidence_by_scope'] = {
            r['scope']:{c:[1] for c in self.covers if c in r['claims']} for r in self.rows}
        return data

    def test_shared_evidence_does_not_expand_six_plus_one_to_entire_group(self):
        for mode in ('clear', 'not_applicable'):
            data = self.release(mode)
            items = data['control_review']
            text = review.assemble(data, self.catalog)
            self.assertEqual(data['constraints'][0]['clearance']['covers'], self.covers)
            self.assertEqual(review.validate(text, data, self.catalog), items)
            # A tampered report cannot borrow the shared evidence of its neighbours.
            with self.assertRaises(ValueError):
                review.validate(text.replace(self.claims[0], self.claims[6], 1), data, self.catalog)
            data['constraints'][0]['clearance']['covers'].append(self.claims[6])
            with self.assertRaises(ValueError):
                review.validate(text, data, self.catalog)

    def test_require_mapping_only_for_new_protocol_releases(self):
        data = self.release()
        proof = data['control_review'][self.ident].pop('evidence_by_scope')
        with self.assertRaises(ValueError):
            review.assemble(data, self.catalog)
        old = dict(self.catalog, require_r6_evidence=False, obligations=[{k:v for k,v in r.items() if k != 'review_groups'}
                                              for r in self.rows])
        review.validate(review.assemble(data, old), data, old)
        continued = draft(dict(id=self.ident))
        continued['control_review'][self.ident]['evidence_by_scope'] = proof
        with self.assertRaises(ValueError):
            review.assemble(continued, self.catalog)

    def test_other_seat_cannot_bypass_scope_proofs_through_coverage(self):
        self.rows[1]['claims'] = self.claims[:-1]
        coverage = [{k:r[k] for k in ('id', 'scope', 'claims', 'covered')} for r in self.rows]
        private = dict(prior_ids=[], baseline={}, obligations=[], peers={}, coverage=coverage,
                       require_r6_evidence=True)
        for mode in ('clear', 'not_applicable'):
            valid = self.release(mode)
            text = review.assemble(valid, private)
            review.validate(text, valid, private)
            unbound = self.release(mode)
            del unbound['control_review'][self.ident]['evidence_by_scope']
            with self.assertRaises(ValueError):
                review.assemble(unbound, private)
            with self.assertRaises(ValueError):
                review.validate(review._block(unbound['control_review']), valid, private)

    def test_each_scope_requires_its_own_exact_intersection(self):
        self.rows[1]['claims'] = self.claims[:-1]
        self.rows[1].pop('review_groups')
        valid = self.release()
        review.validate(review.assemble(valid, self.catalog), valid, self.catalog)
        for bad in ['missing_scope', 'extra_scope', 'cross_scope', 'missing_claim', 'unknown', 'duplicate']:
            data = self.release()
            proof = data['control_review'][self.ident]['evidence_by_scope']
            covers = data['constraints'][0]['clearance']['covers']
            if bad == 'missing_scope':
                del proof['add']
            elif bad == 'extra_scope':
                proof['holding'] = proof['entry']
            elif bad == 'cross_scope':
                proof['add'][self.claims[8]] = [1]
            elif bad == 'missing_claim':
                del proof['entry'][self.claims[1]]
            elif bad == 'unknown':
                covers.append('a' * 64)
            else:
                covers.append(covers[0])
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                review.assemble(data, self.catalog)

    def test_proof_positions_only_reference_this_round_evidence(self):
        for invalid in [None, [], 'group-1', [0], [-1], [2], [True], [1.0], ['1'], [1, 1]]:
            data = self.release()
            data['control_review'][self.ident]['evidence_by_scope']['entry'][self.claims[0]] = invalid
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                review.assemble(data, self.catalog)
