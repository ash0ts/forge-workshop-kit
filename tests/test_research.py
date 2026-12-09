

def test_composition_normalizes_recorded_lessons_without_inventing_text():
    from forge_workshop_kit.research import normalize_composition
    original = {'decision': 'KEEP', 'lessons': [
        {'lesson': 'The candidate tied on validation.', 'limits': 'Only one seed was tested.'}]}
    normalized = normalize_composition(original)
    assert normalized['lesson'] == original['lessons'][0]['lesson']
    assert normalized['limits'] == original['lessons'][0]['limits']
    assert 'lesson' not in original
    assert normalized['lessons'] == original['lessons']
    assert 'no new inference' in normalized['lesson_normalization']


def test_composition_rejects_missing_or_unstructured_lessons():
    import pytest
    from forge_workshop_kit.research import normalize_composition
    for decision in ({}, {'lesson': 'It worked'}, {'lessons': ['It worked']},
                     {'lessons': [{'lesson': 'It worked', 'limits': None}]}):
        with pytest.raises(ValueError, match='lesson and its limits'):
            normalize_composition(decision)


def test_composition_rejects_test_parent_before_any_stage_or_request():
    import pytest
    from forge_workshop_kit.research import compose
    class NoExecution:
        def stage(self, *args, **kwargs):
            raise AssertionError('Rejected evidence must not start work')
    with pytest.raises(ValueError, match='Only validation'):
        compose(NoExecution(), 1, 'source', {'split': 'test'}, [{'split': 'validation'}])


def test_parallel_frontier_fleet_records_fork_lineage_and_requires_reviews(tmp_path):
    import pytest
    from forge_workshop_kit import WorkshopSession
    from forge_workshop_kit.research import (
        choose_adoption_with_compass,
        compute_compass_summary,
        compute_compass_svg,
        probe_frontier_fleet,
    )
    from forge_workshop_kit.session import digest

    session = WorkshopSession('learner/solar', 'solar-autoresearch', state_dir=tmp_path)
    parent = {
        'stage_id': 'parent-stage-1234',
        'source': 'parent-src',
        'config': {'steps': 40, 'batch_size': 8, 'width': 8},
        'metrics': {'validation_error': 0.125},
        'lessons': [{'lesson': 'Zero-init output layer.', 'limits': 'Single seed.'}],
    }
    cands = [
        {'title': 'Masked L1', 'rationale': 'Robust pixel loss', 'source': 'src-a', 'fingerprint': digest({'candidate.py': 'src-a'})},
        {'title': 'Heavy width', 'rationale': 'Wider conv', 'source': 'src-b', 'fingerprint': digest({'candidate.py': 'src-b'})},
    ]

    with pytest.raises(ValueError, match='Review Candidate A'):
        probe_frontier_fleet(session, 1, parent, cands, lambda *a: {})

    for idx, cand in enumerate(cands):
        with session.stage(f'images/round-1/review-{idx}') as st:
            st.record({'reviewed_fingerprint': cand['fingerprint'], 'note': 'Reviewed diff'})

    def fake_runner(name, src, cfg):
        if name.endswith('0'):
            return {'stage_id': 'st-a', 'source': src, 'config': cfg, 'split': 'validation', 'metrics': {'validation_error': 0.112}}
        heavy_cfg = {**cfg, 'steps': 400}
        return {'stage_id': 'st-b', 'source': src, 'config': heavy_cfg, 'split': 'validation', 'metrics': {'validation_error': 0.1245}}

    results = probe_frontier_fleet(session, 1, parent, cands, fake_runner, max_workers=2)
    assert [r['frontier_branch'] for r in results] == ['branch-A', 'branch-B']
    assert all(r['fork_from_stage'] == 'parent-stage-1234' for r in results)
    assert results[0]['shared_lessons'] == parent['lessons']

    compass = compute_compass_summary(session, parent)
    assert compass['frontier_leader'] == 'images/round-1/probe-result-0'
    assert 'images/round-1/probe-result-1' in compass['underperforming_branches']
    svg = compute_compass_svg(compass)
    assert 'Compute Compass' in svg and '<svg' in svg

    # Compute Compass rejects 10x compute for <1% relative MAE improvement, but adopts genuine efficiency gains.
    kept, why_reject = choose_adoption_with_compass(parent, results[1])
    assert kept is parent and 'underperforming investment' in why_reject
    adopted, why_adopt = choose_adoption_with_compass(parent, results[0])
    assert adopted is results[0] and 'Adopted candidate' in why_adopt

