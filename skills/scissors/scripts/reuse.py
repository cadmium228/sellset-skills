"""Find reusable local outputs across revisions. No build commands are run."""
import argparse
from graphlib import TopologicalSorter
import hashlib
import json
from pathlib import Path
import sys


def unique(pairs):
    result = {}
    for name, value in pairs:
        if name in result:
            raise ValueError(f'Duplicate key: {name}')
        result[name] = value
    return result


def digest(value):
    raw = json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False, separators=(',', ':'))
    return hashlib.sha256(raw.encode()).hexdigest()


def project_file(root, name):
    path = Path(name)
    resolved = (root / path).resolve()
    if path.anchor or not resolved.is_relative_to(root) or resolved == root:
        raise ValueError(f'Expected a relative project file: {name}')
    return resolved


def names(stage, field):
    items = stage.get(field, [])
    if (not isinstance(items, list) or not all(isinstance(x, str) and x.strip() for x in items)
            or len(items) != len(set(items))):
        raise ValueError(f'{field} must be a list of distinct, nonempty strings')
    return items


def read_plan(root):
    stages = json.loads(project_file(root, 'src/reuse.json').read_text(encoding='utf-8-sig'),
                        object_pairs_hook=unique)
    if not isinstance(stages, dict) or not stages:
        raise ValueError('Expected a nonempty object of named build stages')
    owners = {}
    graph = {}
    tools = Path(__file__).resolve().parent
    for name, stage in stages.items():
        if not name.strip() or not isinstance(stage, dict):
            raise ValueError('Each stage needs a name and a definition')
        unknown = set(stage) - {'inputs', 'outputs', 'needs', 'helpers', 'settings'}
        if unknown:
            raise ValueError(f'{name}: unknown fields {sorted(unknown)}')
        deps = names(stage, 'needs')
        if set(deps) - stages.keys():
            raise ValueError(f'{name}: unknown dependencies {sorted(set(deps) - stages.keys())}')
        if not (deps or names(stage, 'inputs')) or not names(stage, 'outputs'):
            raise ValueError(f'{name}: define inputs or needs, and at least one output')
        graph[name] = set(deps)
        for helper in names(stage, 'helpers'):
            path = project_file(tools, helper)
            if path.parent != tools or path.suffix != '.py' or not path.is_file():
                raise ValueError(f'{name}: unknown Scissors helper {helper}')
        for output in stage['outputs']:
            path = project_file(root, output)
            if path in owners:
                raise ValueError(f'{name}: output {output} already belongs to {owners[path]}')
            owners[path] = name
    for name, stage in stages.items():
        for item in names(stage, 'inputs'):
            owner = owners.get(project_file(root, item))
            if owner:
                graph[name].add(owner)
    return stages, graph


def plan(root, record):
    stages, deps = read_plan(root)
    if record - stages.keys():
        raise ValueError(f'Unknown stages: {sorted(record - stages.keys())}')
    folder = project_file(root, 'work/.scissors/reuse')
    if 'public' in (s.casefold() for s in folder.parts):
        raise ValueError('Keep build records outside public/')
    hashes = {}
    results = {}
    verified = {}
    pending = []

    def sha(path):
        if path not in hashes:
            with path.open('rb') as handle:
                h = hashlib.sha256()
                for block in iter(lambda: handle.read(1024 * 1024), b''):
                    h.update(block)
                hashes[path] = h.hexdigest()
        return hashes[path]

    def files(items):
        return {name: sha(path) if path.is_file() else None
                for name in items for path in [project_file(root, name)]}

    for name in TopologicalSorter(deps).static_order():
        stage = stages[name]
        blocked = sorted(deps[name] - verified.keys())
        inputs = files(stage.get('inputs', []))
        missing = [p for p, checksum in inputs.items() if not checksum]
        if blocked or missing:
            results[name] = dict(action='wait', dependencies=blocked, missing_inputs=missing)
            continue
        helpers = {h: sha(Path(__file__).resolve().parent / h) for h in stage.get('helpers', [])}
        signature = digest(['scissors-stage-v1', name, stage, inputs, helpers,
                            {key: verified[key] for key in sorted(deps[name])}])
        outputs = files(stage['outputs'])
        absent = [p for p, checksum in outputs.items() if not checksum]
        if absent:
            results[name] = dict(action='build', missing_outputs=absent)
            continue
        fingerprint = digest(outputs)
        receipt = folder / signature / (fingerprint + '.json')
        data = dict(inputs=signature, outputs=fingerprint)
        if receipt.is_file():
            if receipt.is_symlink() or json.loads(receipt.read_text(encoding='utf-8')) != data:
                raise ValueError(f'{name}: damaged reuse record at {receipt}')
            results[name] = dict(action='reuse', files=stage['outputs'])
        elif name in record:
            pending.append((receipt, data))
            results[name] = dict(action='record', files=stage['outputs'])
        elif receipt.parent.is_dir():
            results[name] = dict(action='inspect', reason='Outputs changed since review')
            continue
        else:
            results[name] = dict(action='build', reason='Inputs changed or no matching review')
            continue
        verified[name] = fingerprint

    unavailable = record - verified.keys()
    if unavailable:
        reasons = {name: results[name] for name in sorted(unavailable)}
        raise ValueError(f'Cannot record incomplete stages: {reasons}')
    for path, data in pending:
        path.parent.mkdir(parents=True, exist_ok=True)
        if path.resolve().parent.parent != folder:
            raise ValueError('Unexpected reuse directory')
        with path.open('x', encoding='utf-8') as stream:
            json.dump(data, stream)
    return results


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('project', type=Path, nargs='?', default=Path.cwd())
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument('--record', nargs='+', metavar='STAGE', help='Register only outputs already built and reviewed')
    mode.add_argument('--check', action='store_true', help='Return 1 unless every declared stage can be reused')
    args = cli.parse_args()
    result = plan(args.project.resolve(strict=True), set(args.record or ()))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return int(args.check and any(v['action'] != 'reuse' for v in result.values()))


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (OSError, ValueError, RuntimeError) as exc:
        sys.exit(f'Reuse: {exc}')
