"""Publish saved receipts. None of these functions train a model or call inference."""
from __future__ import annotations

import hashlib
import json
import os
import re
import tempfile
import time
import uuid
from pathlib import Path
from functools import wraps

from filelock import FileLock

from .session import digest, safe_name, write_json, relative_path
from .manifest import get_workshop, template


def _workshop_labels(session):
    try:
        return get_workshop(session.workshop)
    except ValueError:
        # Source rehearsals may have used the notebook slug as their identity.
        # Resolve its labels without changing saved stage or workspace identities.
        try:
            return template(session.workshop)
        except ValueError:
            return {'title': session.workshop, 'comparison_labels': {}}


def credentials():
    import wandb
    key = os.getenv('WANDB_API_KEY') or wandb.Api().api_key
    if not key:
        raise PermissionError('No Forge login. Locally run uv run wandb login. Hosted: reopen your editable notebook session.')
    return key


def _serialized(method):
    @wraps(method)
    def publish(self, *args, **kwargs):
        # Publication does not hold the journal lock or block execution writes.
        with FileLock(str(self.session.root / '.publication.lock'), timeout=180):
            return method(self, *args, **kwargs)
    return publish


class Publisher:
    def __init__(self, session):
        import wandb
        self.session = session
        self.entity, self.project = session.project.split('/')
        self.api = wandb.Api(api_key=credentials(), timeout=30)

    @_serialized
    def check_access(self):
        result = self.api._service_api.execute_graphql(
            'query($e:String!,$p:String!){project(entityName:$e,name:$p){name internalId}}',
            {'e': self.entity, 'p': self.project})
        if not result.get('project'):
            raise PermissionError('Project is absent or unreadable. Create it in your own Forge account first.')
        # A progress write verifies write access without inference or training.
        with self.run(self.session.workspace_id[:20]+'-access', 'Project access check', 'workshop-access') as run:
            run.summary['write_verified'] = True
        return dict(project=self.session.project, write_access=True, model_calls=0,
                    compute='Notebook CPU; no separate workshop service')

    def run(self, run_id, name, job_type, config=None):
        import wandb
        try:
            return wandb.init(entity=self.entity, project=self.project, id=run_id,
                name=name, job_type=job_type, resume='allow', reinit='create_new',
                config={'workshop_id': self.session.workshop, 'workshop_version': self.session.version,
                        'workspace_id': self.session.workspace_id,
                        'notebook_identity': self.session.identity.get('notebook_identity'), **(config or {})},
                settings=wandb.Settings(disable_git=True, init_timeout=45,
                    finish_timeout=60, finish_timeout_raises=True))
        except Exception as error:
            if 'run id' in str(error).lower() and 'in use' in str(error).lower():
                raise RuntimeError(
                    'The W&B SDK retained a stream after initialization failed. '
                    'Restart the notebook kernel, restore saved work, and choose Retry publication. '
                    'Do not rerun the completed experiment.') from error
            raise

    def publish_progress(self):
        # A slow artifact upload cannot delay a help request or progress update.
        with FileLock(str(self.session.root / '.progress-publication.lock'), timeout=0):
            return self._publish_progress()

    def _publish_progress(self):
        import wandb
        state = self.session.read()
        progress = {**state['progress'], 'failed_executions':[
            r['name'] for r in state['stages'].values() if r['status']=='failed']}
        summary = {**progress, 'updated_at': progress.get('updated_at', time.time())}
        path = self.session.project + '/' + self.session.workspace_id[:24]
        try:
            run = self.api.run(path)
        except (wandb.errors.CommError, ValueError) as error:
            if not any(term in str(error).lower() for term in ('not found', 'could not find', 'does not exist')):
                raise
            with self.run(self.session.workspace_id[:24], self.session.workshop + ' / progress',
                          'workshop-progress') as run:
                run.summary.update(summary)
                return run.url
        run.summary.update(summary)
        return run.url

    @_serialized
    def publish_stages(self):
        import wandb
        result = {}
        for stage in self.session.read()['stages'].values():
            if stage['status'] == 'running':
                continue
            if stage.get('published'):
                result[stage['id']] = stage['published']
                continue
            with tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                files = {}
                with self.session.lock:
                    for index, relative in enumerate(stage['files']):
                        relative = relative_path(relative)
                        source = _safe_file(self.session.root, relative)
                        content = source.read_bytes()
                        name = f'files/{index}/' + source.name
                        destination = root / name
                        destination.parent.mkdir(parents=True, exist_ok=True)
                        destination.write_bytes(content)
                        files[relative] = {'artifact_path': name, 'sha256': hashlib.sha256(content).hexdigest()}
                    write_json(root / 'execution.json', stage)
                _seal_snapshot(root)
                with self.run(stage['id'], stage['name'], 'workshop-experiment', {
                        'stage': stage['name'], 'source_fingerprint': stage['source_fingerprint'],
                        'experiment': stage['config'], 'inputs': stage['inputs']}) as run:
                    run.summary.update({'status': stage['status'], 'seconds': stage.get('ended_at', time.time()) - stage['started_at']})
                    value = stage.get('result', {})
                    if isinstance(value, dict):
                        run.summary.update(value.get('metrics', {}))
                        for step, loss in enumerate(value.get('losses', [])):
                            run.log({'training_step': step, 'training_loss': loss})
                        if value.get('trace'):
                            run.summary['agent_lens'] = value['trace'].get('url')
                    artifact = wandb.Artifact('execution-' + stage['id'], type='workshop-execution')
                    for path in sorted(root.rglob('*')):
                        if path.is_file():
                            artifact.add_file(str(path), name=path.relative_to(root).as_posix())
                    logged = run.log_artifact(artifact).wait(timeout=120)
                    for details in files.values():
                        details['reference'] = logged.get_entry(details['artifact_path']).ref_url()
                    result[stage['id']] = run.url
                    with self.session.transaction() as state:
                        state['stages'][stage['id']].update(published=result[stage['id']],
                            artifact_url=logged.url, artifact_ref=logged.qualified_name, artifact_files=files)
        return result

    def _publish_snapshot(self, directory, name, kind, metadata):
        import wandb
        root = Path(directory)
        artifact = wandb.Artifact(name, type=kind, metadata=metadata)
        for path in sorted(root.rglob('*')):
            if path.is_file():
                artifact.add_file(str(path), name=path.relative_to(root).as_posix())
        with self.run(self.session.workspace_id[:20] + '-files',
                      self.session.workshop + ' / saved files', 'workshop-checkpoint') as run:
            logged = run.log_artifact(artifact, aliases=['latest']).wait(timeout=120)
        return logged.qualified_name

    @_serialized
    def publish_checkpoint(self):
        """Upload immutable copied bytes, not a journal that can change during upload."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            with self.session.lock:
                state = self.session.read()
                references = {}
                paths = {'identity.json': self.session.root / 'identity.json',
                         'journal.json': self.session.state_path}
                for stage in state['stages'].values():
                    published_files = _path_map(stage.get('artifact_files', {}))
                    for relative in stage.get('files', []):
                        relative = relative_path(relative)
                        published = published_files.get(relative)
                        if published and stage.get('artifact_ref') and published.get('sha256'):
                            references[relative] = {
                                'artifact': stage['artifact_ref'],
                                'artifact_path': relative_path(published['artifact_path']),
                                'sha256': published['sha256']}
                        else:
                            paths[relative] = self.session.file(relative)
                for relative, source in paths.items():
                    _safe_file(self.session.root, relative)
                    destination = _safe_file(root, relative)
                    destination.parent.mkdir(parents=True, exist_ok=True)
                    destination.write_bytes(source.read_bytes())
                write_json(root / 'checkpoint.json', {'captured_at': time.time()})
                write_json(root / 'output-references.json', references)
            _seal_snapshot(root)
            return self._publish_snapshot(root, 'workspace-' + self.session.workspace_id,
                'workshop-checkpoint', self.session.identity)

    @_serialized
    def publish_request_ledger(self):
        """Save request recovery and accounting without uploading trained outputs."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            with self.session.lock:
                state = self.session.read()
                ledger = {key: state[key] for key in _ACCOUNTING_KEYS if key in state}
                write_json(root / 'identity.json', self.session.identity)
                write_json(root / 'ledger.json', {'captured_at': time.time(), 'state': ledger})
            _seal_snapshot(root)
            return self._publish_snapshot(root, 'requests-' + self.session.workspace_id,
                'workshop-request-ledger', self.session.identity)

    def _artifact(self, name, kind):
        import wandb
        try:
            return self.api.artifact(name, type=kind)
        except wandb.errors.CommError as error:
            if 'not found' in str(error).lower() or 'does not exist' in str(error).lower():
                return None
            raise

    def _restore_outputs(self, root, checksums, state):
        """Resolve explicit immutable entries without W&B's dependency-count limit."""
        if 'output-references.json' not in checksums:
            return {}  # Older checkpoints embedded files or native artifact references.
        references = _path_map(json.loads((root / 'output-references.json').read_text(encoding="utf-8")))
        allowed = {relative_path(path) for stage in state['stages'].values() for path in stage.get('files', [])}
        artifacts, verified = {}, {}
        for relative, reference in references.items():
            destination = _safe_file(root, relative)
            if relative not in allowed or relative in checksums:
                raise ValueError('Checkpoint references an unexpected output.')
            name = reference['artifact']
            if not re.fullmatch(re.escape(self.session.project) + r'/[^/:]+:v[0-9]+', name):
                raise ValueError('Checkpoint output must use an immutable artifact in this project.')
            entry = relative_path(reference['artifact_path'])
            _safe_file(root, entry)
            if name not in artifacts:
                artifacts[name] = self.api.artifact(name, type='workshop-execution')
            with tempfile.TemporaryDirectory() as directory:
                downloaded = artifacts[name].get_entry(entry).download(root=directory)
                content = Path(downloaded).read_bytes()
            checksum = hashlib.sha256(content).hexdigest()
            if checksum != reference['sha256']:
                raise ValueError('Checkpoint output checksum mismatch')
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(content)
            verified[relative] = checksum
        return verified

    def restore(self, artifact=None):
        """Verify a complete snapshot, then install files before its completion journal."""
        saved = self._artifact(artifact or
            f'{self.session.project}/workspace-{self.session.workspace_id}:latest',
            'workshop-checkpoint')
        ledger = self._artifact(
            f'{self.session.project}/requests-{self.session.workspace_id}:latest',
            'workshop-request-ledger')
        if saved is None and ledger is None:
            return {'status': 'new', 'completed': 0}
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            checkpoint_root, ledger_root = root / 'checkpoint', root / 'requests'
            checkpoint_state, request_state, checksums = None, None, {}
            checkpoint_time = 0
            if saved is not None:
                saved.download(root=str(checkpoint_root))
                checksums = _verify_snapshot(checkpoint_root, self.session.identity)
                if 'journal.json' not in checksums:
                    raise ValueError('Checkpoint has no verified journal.')
                checkpoint_state = json.loads((checkpoint_root / 'journal.json').read_text(encoding="utf-8"))
                _normalize_stage_paths(checkpoint_state)
                checksums.update(self._restore_outputs(checkpoint_root, checksums, checkpoint_state))
                for stage in checkpoint_state['stages'].values():
                    if any(relative not in checksums for relative in stage.get('files', [])):
                        raise ValueError('Checkpoint omits an execution output.')
                if 'checkpoint.json' in checksums:
                    checkpoint_time = json.loads((checkpoint_root / 'checkpoint.json').read_text(encoding="utf-8"))['captured_at']
            if ledger is not None:
                ledger.download(root=str(ledger_root))
                ledger_checksums = _verify_snapshot(ledger_root, self.session.identity)
                if 'ledger.json' not in ledger_checksums:
                    raise ValueError('Request artifact has no verified ledger.')
                request_state = json.loads((ledger_root / 'ledger.json').read_text(encoding="utf-8"))
            # A failed download or checksum has made no changes to the workspace.
            with self.session.lock:
                local = self.session.read()
                restored = checkpoint_state if checkpoint_state is not None else local
                restored = json.loads(json.dumps(restored))
                _merge_accounting(restored, local)
                if request_state is not None:
                    _merge_accounting(restored, request_state['state'],
                        include_provider_state=request_state['captured_at'] >= checkpoint_time)
                # Existing local work wins over an older downloaded checkpoint.
                if checkpoint_state is not None:
                    _merge_local_work(restored, local)
                    for relative in checksums:
                        if relative in ('identity.json', 'journal.json', 'checkpoint.json', 'output-references.json'):
                            continue
                        destination = _safe_file(self.session.root, relative)
                        content = (checkpoint_root / relative).read_bytes()
                        if destination.exists() and destination.read_bytes() != content:
                            raise ValueError('Restored output conflicts with a local file; no journal was replaced.')
                    for relative in checksums:
                        if relative in ('identity.json', 'journal.json', 'checkpoint.json', 'output-references.json'):
                            continue
                        _atomic_bytes(_safe_file(self.session.root, relative),
                                      (checkpoint_root / relative).read_bytes())
                _normalize_stage_paths(restored)
                write_json(self.session.state_path, restored)
        return {'status': 'restored', 'completed': len(self.session.completed())}


_ACCOUNTING_KEYS = ('requests', 'accounting_stop', 'provider_failures', 'provider_cooldown', 'telemetry_ingestion')


def _path_map(rows):
    normalized = {}
    for path, value in rows.items():
        key = relative_path(path)
        if key in normalized and normalized[key] != value:
            raise ValueError('Conflicting checkpoint paths after separator normalization.')
        normalized[key] = value
    return normalized


def _normalize_stage_paths(state):
    for stage in state.get('stages', {}).values():
        stage['files'] = list(dict.fromkeys(relative_path(path) for path in stage.get('files', [])))
        if 'artifact_files' in stage:
            stage['artifact_files'] = _path_map(stage['artifact_files'])
            for item in stage['artifact_files'].values():
                item['artifact_path'] = relative_path(item['artifact_path'])


def _safe_file(root, relative):
    root = Path(root).resolve()
    path = Path(relative_path(relative))
    destination = root / path
    if any(parent.is_symlink() for parent in (destination, *destination.parents) if parent != root):
        raise ValueError('Unsafe checkpoint path')
    if not destination.resolve().is_relative_to(root):
        raise ValueError('Unsafe checkpoint path')
    return destination


def _atomic_bytes(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + '.tmp-' + uuid.uuid4().hex)
    try:
        temporary.write_bytes(content)
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def _seal_snapshot(root, referenced_checksums=None):
    key = credentials().encode()
    checksums = dict(referenced_checksums or {})
    for path in sorted(root.rglob('*')):
        if not path.is_file():
            continue
        content = path.read_bytes()
        if len(key) > 15 and key in content:
            raise ValueError('A selected checkpoint file contains the active credential. Remove it before publishing.')
        checksums[path.relative_to(root).as_posix()] = hashlib.sha256(content).hexdigest()
    write_json(root / 'checksums.json', checksums)


def _verify_snapshot(root, identity):
    root = Path(root)
    raw_checksums = json.loads((root / 'checksums.json').read_text(encoding="utf-8"))
    checksums = _path_map(raw_checksums)
    if 'identity.json' not in checksums:
        raise ValueError('Checkpoint has no verified identity.')
    for raw_relative, checksum in raw_checksums.items():
        relative = relative_path(raw_relative)
        source = _safe_file(root, relative)
        legacy = root / raw_relative
        if not source.exists() and legacy.is_file() and not legacy.is_symlink():
            if not legacy.resolve().is_relative_to(root.resolve()):
                raise ValueError('Unsafe checkpoint path')
            source.parent.mkdir(parents=True, exist_ok=True)
            source.write_bytes(legacy.read_bytes())
        if hashlib.sha256(source.read_bytes()).hexdigest() != checksum:
            raise ValueError('Checkpoint checksum mismatch')
    saved_identity = json.loads((root / 'identity.json').read_text(encoding="utf-8"))
    stable = ('project', 'workshop', 'version', 'workspace_id', 'notebook_identity')
    if any(saved_identity.get(key) != identity.get(key) for key in stable):
        raise ValueError('Checkpoint belongs to another notebook, project, or release.')
    return checksums


def _request_time(row):
    return row.get('updated_at') or row.get('ended_at') or row.get('started_at') or 0


def _merge_accounting(target, source, *, include_provider_state=True):
    requests = target.setdefault('requests', {})
    for key, incoming in source.get('requests', {}).items():
        current = requests.get(key)
        if current is None:
            requests[key] = incoming
            continue
        for field in ('request_fingerprint', 'envelope_fingerprint'):
            if current.get(field) and incoming.get(field) and current[field] != incoming[field]:
                raise ValueError('Saved request identity has conflicting provider settings.')
        if current.get('status') == 'complete' and incoming.get('status') != 'complete':
            continue
        if ((incoming.get('status') == 'complete' and current.get('status') != 'complete')
                or _request_time(incoming) > _request_time(current)):
            requests[key] = incoming
    if source.get('accounting_stop'):
        target['accounting_stop'] = source['accounting_stop']
    if source.get('telemetry_ingestion'):
        current_ing = target.setdefault('telemetry_ingestion', {})
        incoming_ing = source['telemetry_ingestion']
        current_ing['budget_bytes'] = incoming_ing.get('budget_bytes', current_ing.get('budget_bytes', 0))
        current_ing['blocked_exports'] = max(int(current_ing.get('blocked_exports', 0)), int(incoming_ing.get('blocked_exports', 0)))
        exports = current_ing.setdefault('exports', {})
        exports.update(incoming_ing.get('exports') or {})
        current_ing['used_bytes'] = max(
            int(current_ing.get('used_bytes', 0)),
            int(incoming_ing.get('used_bytes', 0)),
            sum(int(item.get('bytes', 0)) for item in exports.values()),
        )
    if include_provider_state:
        for key in ('provider_failures', 'provider_cooldown'):
            if key in source:
                target[key] = source[key]


def _merge_local_work(restored, local):
    for key, row in local.get('stages', {}).items():
        previous = restored.setdefault('stages', {}).get(key)
        if previous is None or (previous.get('status') != 'complete' and
                (row.get('status') == 'complete' or _request_time(row) >= _request_time(previous))):
            restored['stages'][key] = row
    for key, row in local.get('drafts', {}).items():
        previous = restored.setdefault('drafts', {}).get(key, {})
        if _request_time(row) >= _request_time(previous):
            restored['drafts'][key] = row
    def merge_receipts(saved, newer):
        merged = dict(saved)
        for key, value in newer.items():
            old = merged.get(key)
            if isinstance(old, dict) and isinstance(value, dict):
                merged[key] = merge_receipts(old, value)
            elif (key.endswith('status') and old == 'published') or (key == 'verified' and old is True):
                continue
            else:
                merged[key] = value
        return merged
    restored['publications'] = merge_receipts(restored.get('publications', {}), local.get('publications', {}))
    if _request_time(local.get('progress', {})) >= _request_time(restored.get('progress', {})) and local.get('progress'):
        restored['progress'] = local['progress']
    if local.get('view'):
        restored['view'] = local['view']
    for key in ('retries', 'recovery', 'reviews', 'releases'):
        if local.get(key):
            restored.setdefault(key, {}).update(local[key])
    for key, row in local.get('managed_jobs', {}).items():
        old = restored.setdefault('managed_jobs', {}).get(key, {})
        if not old.get('job_id') or row.get('job_id'):
            restored['managed_jobs'][key] = row
    for key, row in local.get('advanced_comparisons', {}).items():
        old = restored.setdefault('advanced_comparisons', {}).get(key)
        if old is None:
            restored['advanced_comparisons'][key] = row
            continue
        if old.get('plan') != row.get('plan'):
            raise ValueError('Saved advanced comparison has conflicting request plans.')
        for request_id, receipt in row.get('requests', {}).items():
            previous = old.setdefault('requests', {}).get(request_id)
            if previous and previous.get('request') != receipt.get('request'):
                raise ValueError('Saved advanced request contents conflict.')
            if previous is None or (previous.get('status') == 'pending' and receipt.get('status') != 'pending'):
                old['requests'][request_id] = receipt
        # An accounting stop survives restore even when another snapshot has a result.
        if row.get('stop'):
            old['stop'] = row['stop']
        if row.get('result') and not old.get('result'):
            old['result'] = row['result']


def monitor(projects, workshop_id, *, api=None):
    """Compatibility entry point; monitoring has no publication dependencies."""
    from .monitoring import monitor as read_progress
    return read_progress(projects, workshop_id, api=api)


def _save_comparison_receipt(session, key, label, record):
    with session.transaction() as state:
        state['publications'].setdefault(key, {})[label] = dict(record)
        if record.get('run_id'):
            state['publications']['comparison-version/' + record['run_id']] = dict(record)


def comparison_metrics(session, name, rows, summary=None):
    """Only average row metrics declared as means; F1/AP must come from the scorer."""
    specs = _workshop_labels(session).get('comparisons', {}).get(name, {}).get('metrics', [])
    if not specs:
        specs = [{'key': 'error', 'aggregate': 'mean', 'summary_key': 'error_mean'}]
    result = {}
    for spec in specs:
        key = spec['key']
        values = [row.get('error') if key == 'error' else row.get('scores', {}).get(key) for row in rows]
        available = [v for v in values if v is not None]
        value = (summary or {}).get(key)
        if spec.get('aggregate') == 'mean':
            value = sum(available) / len(available) if available else None
        result[name + '/' + spec.get('summary_key', key)] = value
        result[name + '/' + key + '_available'] = len(available)
    result['planned_scores'] = len(rows)
    result['available_scores'] = sum(row.get('error') is not None for row in rows)
    return result


def publish_comparison(session, name, versions, *, summaries=None, enable_ces=None):
    """Publish saved rows once per destination; retries do not execute predictions."""
    from filelock import FileLock
    from .endpoints import ces_enabled
    _validate_comparison_inputs(versions)
    use_ces = (
        ces_enabled(enable_ces)
        if enable_ces is not None
        else bool(getattr(session, 'enable_ces', False) or ces_enabled())
    )
    publisher = session.connect()
    labels = _workshop_labels(session)['comparison_labels']
    receipt_key = 'comparison/' + digest([name, versions] if summaries is None else [name, versions, summaries])[:24]
    # Two notebook cells may retry publication, but must not publish the same rows together.
    with FileLock(str(session.root / ('.comparison-name-' + digest(name)[:24] + '.lock'))):
        for label, rows in versions.items():
            if len({r['case_id'] for r in rows}) != len(rows):
                raise ValueError('Each version needs one saved row per case identity.')
            run_id = digest([session.workspace_id, name, label, rows])[:32]
            from .media import bind_root
            rows = bind_root(rows, session.root)
            publications = session.read()['publications']
            # A comparison can gain a new version without republishing its earlier
            # predictions. Keep one service receipt per exact set of version rows.
            record = publications.get('comparison-version/' + run_id)
            if not record:
                record = publications.get(receipt_key, {}).get(label)
            if not record:
                prior = [value.get(label) for key, value in publications.items()
                         if key.startswith('comparison/') and isinstance(value, dict)]
                matches = [value for value in prior if value and value.get('run_id') == run_id
                           and value.get('comparison_name') == name and value.get('condition') == label]
                record = max(matches, key=lambda value: sum(value.get(field) == 'published'
                             for field in ('wandb_status', 'weave_status', 'native_status', 'ces_status')), default={})
            record = dict(record)
            summary_fingerprint = digest((summaries or {}).get(label, {}))
            if (record.get('summary_fingerprint') not in (None, summary_fingerprint)
                    or (record and 'summary_fingerprint' not in record and label in (summaries or {}))):
                # Correcting an aggregate updates the existing run, not the saved
                # prediction evaluation. Row data and run identity are unchanged.
                record['wandb_status'] = 'pending'
            record['summary_fingerprint'] = summary_fingerprint
            # Older receipts were saved only after the W&B table had been written.
            if record.get('run') and 'wandb_status' not in record:
                record['wandb_status'] = 'published'
            record.update(comparison_name=name, condition=label, run_id=run_id)
            def save():
                _save_comparison_receipt(session, receipt_key, label, record)
            save()
            if record.get('wandb_status') != 'published':
                try:
                    import wandb
                    from .media import wandb_table_data
                    with publisher.run(run_id, name + ' / ' + labels.get(label, label), 'workshop-evaluation', {'condition': label}) as run:
                        columns, data = wandb_table_data(rows)
                        table = wandb.Table(columns=columns, data=data)
                        run.log({'comparison': table})
                        run.summary.update(comparison_metrics(session, name, rows, (summaries or {}).get(label)))
                        url = run.url
                    record.update(wandb_status='published', run=url)
                    record.pop('wandb_error', None)
                except Exception as error:
                    record.update(wandb_status='unavailable', wandb_error=str(error)[:400])
                save()
            if record.get('weave_status') != 'published' or not record.get('weave_verified'):
                try:
                    import weave
                    weave.init(session.project)
                    from .media import weave_value, matches_saved
                    dataset = weave.Dataset(name=safe_name(name + '-' + label + '-cases'), rows=weave_value(rows))
                    if not record.get('dataset'):
                        record['dataset'] = weave.publish(dataset).uri()
                        save()
                    @weave.op()
                    def saved_prediction(case_id: str):
                        return weave_value(next(row for row in rows if row['case_id'] == case_id)['prediction'])
                    @weave.op()
                    def saved_score(case_id: str, output):
                        row = next(row for row in rows if row['case_id'] == case_id)
                        if not matches_saved(output, row['prediction']):
                            raise ValueError('Saved prediction differs from execution')
                        return {'error': row.get('error'), **row.get('scores', {})}
                    from .execution import run_async
                    evaluation = weave.Evaluation(name=safe_name(name + '-' + label + '-evaluation'), dataset=dataset, scorers=[saved_score])
                    if not record.get('weave_evaluated'):
                        _, call = run_async(lambda: evaluation.evaluate.call(evaluation, saved_prediction))
                        record['weave_call_id'] = call.id
                        record['weave_evaluated'] = True
                        save()
                    if not record.get('evaluation'):
                        record['evaluation'] = weave.publish(evaluation, name=safe_name(name + '-' + label + '-evaluation')).uri()
                        save()
                    client = weave.get_client()
                    client.flush()
                    if not record.get('weave_call_id'):
                        raise RuntimeError('This older evaluation has no saved call ID for verification. '
                                           'Its objects are saved, but the evaluation export is unverified.')
                    stored = client.get_call(record['weave_call_id'])
                    if stored.ended_at is None or stored.exception is not None:
                        raise RuntimeError('The stored evaluation is incomplete or failed. '
                                           'The local results remain available; retry publication, not the experiment.')
                    record.update(weave_status='published', weave_verified=True)
                    record.pop('weave_error', None)
                except Exception as error:
                    record.update(weave_status='unavailable', weave_error=str(error)[:400])
                save()
            if record.get('native_status') != 'published' or not record.get('native_verified'):
                if record.get('native_error') and not record.get('native_transport'):
                    record.setdefault('previous_native_error', record['native_error'])
                try:
                    with publisher.run(run_id, name + ' / ' + labels.get(label, label),
                                       'workshop-evaluation', {'condition': label}) as run:
                        try:
                            def save_native(value):
                                record['native_transport'] = value
                                save()
                            if record.get('native_transport', {}).get('marker'):
                                saved_marker = record['native_transport']['marker']
                                try:
                                    verify_run_history(session.project + '/' + run_id, safe_name(name), saved_marker)
                                except EvalTableMarkerMissing:
                                    run.log({safe_name(name): saved_marker})
                            transport = native_table(run, rows, safe_name(name),
                                receipt=record.get('native_transport'), save=save_native)
                            record.update(native=transport['marker'], native_status='published',
                                native_backend='weave', native_verified=transport['verified'],
                                native_url=f'https://forge.coreweave.com/wandb/{session.project}/runs/{run_id}')
                            record.pop('native_error', None)
                        except Exception as error:
                            record.update(native_status='unavailable', native_error=str(error)[:400])
                    if record.get('native_verified'):
                        verify_run_history(session.project + '/' + run_id, safe_name(name), record['native'])
                except Exception as error:
                    record.update(native_status='unavailable', native_error=str(error)[:400])
                save()
        records = session.read()['publications'][receipt_key]
        view_key = 'evaluation-workspace/' + receipt_key.split('/', 1)[1]
        def save_view(value):
            with session.transaction() as state:
                state['publications'][view_key] = value
        try:
            view = publish_eval_workspace(session, safe_name(name), records,
                previous=session.read()['publications'].get(view_key), save=save_view)
            if view.get('status') == 'published':
                with session.transaction() as state:
                    for row in state['publications'][receipt_key].values():
                        row['native_comparison_url'] = view['url']
                        row.pop('native_comparison_error', None)
        except Exception as error:
            with session.transaction() as state:
                for row in state['publications'][receipt_key].values():
                    row['native_comparison_error'] = str(error)[:400]
        if use_ces:
            try:
                studio_comparison(
                    session,
                    name,
                    versions,
                    summaries=summaries,
                    records=session.read()['publications'][receipt_key],
                    save_record=lambda lbl, rec: _save_comparison_receipt(session, receipt_key, lbl, rec),
                    labels=labels,
                )
            except Exception as error:
                with session.transaction() as state:
                    for lbl, row in state['publications'][receipt_key].items():
                        row.update(ces_status='unavailable', ces_error=str(error)[:400])
                        if row.get('run_id'):
                            state['publications']['comparison-version/' + row['run_id']] = dict(row)
        return session.read()['publications'][receipt_key]


def _validate_comparison_inputs(versions):
    from .media import map_values
    seen = {}
    for rows in versions.values():
        for row in rows:
            value = map_values(row['input'], lambda image: {k: v for k, v in image.items() if k != 'path'})
            fingerprint = digest(value)
            if row['case_id'] in seen and seen[row['case_id']] != fingerprint:
                raise ValueError('Compared versions need identical inputs for case ' + row['case_id'] +
                                 '. Keep version names and trace links in outputs or evidence.')
            seen[row['case_id']] = fingerprint


# Keep these entry points patchable for destination-isolation tests.
from .eval_tables import EvalTableMarkerMissing, publish_eval_table as native_table, verify_run_history
from .eval_workspace import publish_workspace as publish_eval_workspace


def studio_comparison(*args, **kwargs):
    from .evaluation_studio import publish_comparison_to_studio

    return publish_comparison_to_studio(*args, **kwargs)


def publish_report(session, conclusion, links):
    import wandb_workspaces.reports.v2 as wr
    if not conclusion.strip():
        raise ValueError('Write your conclusion before publishing.')
    from .aria import report_notes
    aria_notes = report_notes(session)
    receipt_key = 'report-' + digest([conclusion, links] + ([aria_notes] if aria_notes else []))
    saved = session.read()['publications'].get(receipt_key)
    report_manifest = digest(_workshop_labels(session))
    if saved and saved.get('comparison_layout') == 3 and saved.get('report_manifest') == report_manifest:
        url=saved['url']
        entity=session.project.split('/')[0]
        if url.startswith('https://forge.coreweave.com/') and not url.startswith('https://forge.coreweave.com/wandb/'+entity+'/'):
            url=url.replace('https://forge.coreweave.com/','https://forge.coreweave.com/wandb/',1)
        return url
    entity, project = session.project.split('/')
    existing_url = saved['url'].replace('https://forge.coreweave.com/wandb/', 'https://wandb.ai/', 1) if saved else None
    report = wr.Report.from_url(existing_url) if saved else wr.Report(
        entity=entity, project=project, title=_workshop_labels(session)['title'] + ': ' + session.workspace_id[:8],
        description='A participant experiment with saved code, predictions, and execution traces.')
    report.blocks = [wr.H1(text='What I tested'), wr.P(text=conclusion),
        wr.H2(text='Evidence'), *[wr.P(text=wr.Link(text=label, url=url)) for label, url in links.items()],
        wr.PanelGrid(runsets=[wr.Runset(entity=entity, project=project,
            filters=f'Config("workspace_id") == "{session.workspace_id}"')],
            panels=[wr.BarPlot(title=comparison.get('title', name) + ': ' + spec['label'] + (' (' + spec.get('unit', '') + ')' if spec.get('unit') else ''),
                              metrics=[name + '/' + spec.get('summary_key', spec['key'])],
                              orientation='h', max_runs_to_show=20,
                              legend_template='${config:condition}',
                              layout=wr.Layout(w=12, h=5))
                    for name, comparison in _workshop_labels(session).get('comparisons', {}).items()
                    for spec in comparison['metrics'] if spec.get('report', False)])]
    if aria_notes:
        report.blocks += [wr.H2(text='What I checked with ARIA')]
        for note in aria_notes:
            report.blocks += [wr.P(text=f"{note['mode'].title()} investigation: {note['claim']}\nMy assessment: {note['assessment']}. {note['reason']}")]
            for label, key in [('Checked evidence', 'record_url'), ('ARIA conversation', 'conversation_url')]:
                if note.get(key):
                    report.blocks.append(wr.P(text=wr.Link(text=label, url=note[key])))
    report.save()
    url=report.url
    if url.startswith('https://forge.coreweave.com/') and not url.startswith('https://forge.coreweave.com/wandb/'+entity+'/'):
        url=url.replace('https://forge.coreweave.com/','https://forge.coreweave.com/wandb/',1)
    with session.transaction() as state:
        state['publications'][receipt_key] = {'url': url, 'comparison_layout': 3, 'report_manifest': report_manifest}
    return url
