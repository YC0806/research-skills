#!/usr/bin/env python3
"""Check research assets, rebuild their index, and freeze experiment protocols."""
import argparse
import hashlib
import html
import json
import os
import re
import shutil
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import unquote, urlsplit

try:
    import yaml
except ImportError:
    sys.exit('需要 PyYAML：请在可用 Python 环境安装 scripts/requirements.txt。')

TYPES = {'Overview', 'Claim', 'Paper', 'Experiment', 'Evidence', 'Decision', 'Run'}
STATES = {
    'Overview': {'active', 'archived'},
    'Claim': {'proposed', 'investigating', 'testing', 'assessed', 'superseded'},
    'Paper': {'discovered', 'screened', 'reviewed', 'verified'},
    'Experiment': {'draft', 'protocol-frozen', 'running', 'completed', 'aborted'},
    'Evidence': {'recorded', 'superseded'},
    'Decision': {'proposed', 'accepted', 'rejected'},
    'Run': {'running', 'completed', 'failed', 'aborted'},
}
REF_TYPES = {'objective': {'Overview'}, 'active_claims': {'Claim'},
             'related_claims': {'Claim'}, 'claims': {'Claim'}, 'paper': {'Paper'},
             'papers': {'Paper'}, 'experiments': {'Experiment'},
             'experiment': {'Experiment'}, 'evidence': {'Evidence'},
             'decisions': {'Decision'}, 'runs': {'Run'}, 'affected_assets': TYPES}
PATH_KEYS = {'attachments', 'briefs', 'inputs', 'path', 'frozen_manifest',
             'protocol_manifest', 'raw_output_location'}
SECTIONS = {'Claim': ['Claim', 'Question', 'Gap', 'Prior Art Assessment', 'Hypotheses',
                      'Research Plan', 'Evaluation', 'Evidence & Findings', 'Evolution']}
FIELDS = {
    'Overview': ['active_claims', 'decisions'],
    'Claim': ['objective', 'assessment', 'related_claims', 'paper_links', 'plan_items',
              'experiments', 'evidence', 'decisions'],
    'Paper': ['authors', 'publication', 'doi', 'url', 'paper_version', 'attachments',
              'briefs', 'verification_scope', 'reproduction_status'],
    'Experiment': ['claims', 'hypotheses', 'mode', 'inputs'],
    'Evidence': ['claims', 'papers', 'runs', 'relation', 'reliability'],
    'Decision': ['level', 'affected_assets', 'evidence', 'authorization'],
}


# Only identity and independently queried states belong in the document header.
HEADER_FIELDS = {'asset_type', 'slug', 'title', 'status', 'version', 'assessment',
                 'mode', 'level', 'reproduction_status', 'frozen_manifest'}
TABLE_PATTERN = re.compile(r'<!-- asset-table:([a-z_]+) -->\n((?:\|[^\n]*(?:\n|$))+)')
RECORD_TABLES = {'plan_items', 'paper_links', 'source_refs'}


def cell(value):
    if isinstance(value, str):
        return html.escape(value, quote=False).replace('|', '&#124;').replace('\n', '&#10;').replace('`', '&#96;')
    return '`' + html.escape(json.dumps(value, ensure_ascii=False), quote=False).replace('|', '&#124;') + '`'


def uncell(value):
    value = value.strip()
    if value.startswith('`') and value.endswith('`'):
        return json.loads(html.unescape(value[1:-1]))
    return html.unescape(value)


def table(key, value):
    if key in RECORD_TABLES:
        columns = list(dict.fromkeys(k for row in value for k in row))
        if not columns:
            columns = {'plan_items': ['slug', 'title', 'purpose', 'status', 'depends_on', 'hypotheses', 'experiments', 'decisions'],
                       'paper_links': ['paper', 'relation', 'reading_priority', 'coverage', 'review_status'],
                       'source_refs': ['path', 'locator', 'verification']}[key]
        rows = [[row.get(k) for k in columns] for row in value]
    else:
        columns = ['字段', '值']
        rows = list(value.items())
    lines = ['<!-- asset-table:' + key + ' -->',
             '| ' + ' | '.join(columns) + ' |',
             '| ' + ' | '.join('---' for _ in columns) + ' |']
    lines += ['| ' + ' | '.join(cell(v) for v in row) + ' |' for row in rows]
    return '\n'.join(lines)


def body_records(body):
    result = {}
    for match in TABLE_PATTERN.finditer(body):
        key, content = match.groups()
        rows = [[c.strip() for c in line.strip().strip('|').split('|')]
                for line in content.splitlines()]
        if len(rows) < 2 or not all(re.fullmatch(r':?-+:?', c) for c in rows[1]):
            raise ValueError('资产记录表格式错误：' + key)
        columns = rows[0]
        values = []
        for row in rows[2:]:
            if len(row) != len(columns):
                raise ValueError('资产记录表列数错误：' + key)
            values.append([uncell(c) for c in row])
        if key in RECORD_TABLES:
            fields = {key: [dict(zip(columns, row)) for row in values]}
        elif key == 'authorization':
            fields = {key: dict(values)}
        elif key == 'fields':
            fields = dict(values)
        else:
            raise ValueError('未知资产记录表：' + key)
        if result.keys() & fields.keys():
            raise ValueError('正文资产字段重复')
        result.update(fields)
    return result


def digest(path):
    result = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            result.update(block)
    return result.hexdigest()


def read_asset(path):
    if path.suffix == '.json':
        return json.loads(path.read_text()), ''
    text = path.read_text()
    match = re.match(r'\A---\n(.*?)\n---\n(.*)\Z', text, re.S)
    if not match:
        raise ValueError('缺少 YAML frontmatter')
    metadata = yaml.safe_load(match[1])
    if not isinstance(metadata, dict):
        raise ValueError('frontmatter 必须是映射')
    records = body_records(match[2])
    if metadata.keys() & records.keys():
        raise ValueError('字段不能同时维护于头部与正文')
    return {**metadata, **records}, match[2]


def write_asset(path, data, body):
    # Rebuild only marked tables; retain all research prose verbatim.
    body = TABLE_PATTERN.sub('', body)
    header = {k: v for k, v in data.items() if k in HEADER_FIELDS}
    records = {k: v for k, v in data.items() if k not in HEADER_FIELDS}
    for key, section in [('paper_links', 'Prior Art Assessment'), ('plan_items', 'Research Plan')]:
        if key in records:
            block = table(key, records.pop(key))
            marker = '## ' + section + '\n'
            if marker in body:
                body = body.replace(marker, marker + '\n' + block + '\n\n', 1)
            else:
                body += '\n\n' + marker + '\n' + block
    tail = []
    for key in ['source_refs', 'authorization']:
        if key in records:
            tail.append(table(key, records.pop(key)))
    if records:
        tail.insert(0, table('fields', records))
    if tail:
        if '## 资产关联与核验记录' not in body:
            body = body.rstrip() + '\n\n## 资产关联与核验记录\n'
        body = body.rstrip() + '\n\n' + '\n\n'.join(tail) + '\n'
    body = re.sub(r'\n{3,}', '\n\n', body)
    path.write_text('---\n' + yaml.safe_dump(header, allow_unicode=True, sort_keys=False)
                    + '---\n' + body)


def registry(root):
    path = root / 'Registry-assets.yaml'
    return (yaml.safe_load(path.read_text()) or {}) if path.exists() else {}


def resolve(root, ref, aliases):
    filename = unquote(str(ref).split('#', 1)[0])
    seen = set()
    while filename in aliases:
        if filename in seen:
            raise ValueError('别名循环：' + filename)
        seen.add(filename)
        filename = aliases[filename]
    return (root / filename).resolve()


def headings(body):
    result = set()
    for heading in re.findall(r'^#{1,6}\s+(.+?)\s*#*$', body, re.M):
        result.add(re.sub(r'\s', '-', re.sub(r'[^\w\s-]', '', heading.lower())))
    result.update(re.findall(r'<a\s+(?:id|name)=[\"\x27]([^\"\x27]+)', body))
    return result


def asset_ref(root, path):
    """Registry references remain relative to docs, including sibling experiments."""
    return Path(os.path.relpath(path, root)).as_posix()


def experiment_workspaces(root):
    if root.name != 'docs':
        return []
    return sorted(p for p in root.parent.glob('exp-*')
                  if p.is_dir() and not p.is_symlink()
                  and re.fullmatch(r'exp-[a-z0-9]+(?:-[a-z0-9]+)*', p.name))


def workspace_for(root, path):
    for workspace in experiment_workspaces(root):
        if path.resolve().is_relative_to(workspace.resolve()):
            return workspace
    return None


def discover(root):
    assets, errors = {}, []
    candidates = [path for path in root.glob('*.md')
                  if path.name.split('-', 1)[0] in TYPES]
    for folder in ['overview', 'claims', 'literature', 'experiments', 'evidence', 'decisions']:
        candidates.extend((root / folder).rglob('*'))
    for workspace in experiment_workspaces(root):
        candidates.extend((workspace / 'docs').glob('Plan*.md'))
        candidates.extend((workspace / 'runs').rglob('Run-*.json'))
    for path in sorted(candidates):
        relative = Path(asset_ref(root, path))
        if not path.is_file() or any(part in {'frozen', 'briefs', 'attachments'} for part in relative.parts):
            continue
        if relative.parts[:2] == ('claims', 'support'):
            continue
        if path.suffix != '.md' and not (path.suffix == '.json' and path.name.startswith('Run-')):
            continue
        if (relative.parts[0] == 'experiments'
                and (path.name in {'Design.md', 'Implement.md', 'Result.md'}
                     or path.name in {f'{kind}-{path.parent.name}.md'
                                      for kind in ('Design', 'Implement', 'Result')})):
            continue
        try:
            assets[relative.as_posix()] = (path, *read_asset(path))
        except (ValueError, yaml.YAMLError) as exc:
            errors.append(f'{relative}: {exc}')
    return assets, errors


def canonical_protocol(data, body):
    return {key: value for key, value in data.items()
            if key not in {'status', 'frozen_manifest'}}, re.sub(r'\n{3,}', '\n\n', TABLE_PATTERN.sub('', body)).strip()


def validate(root):
    root = root.resolve()
    assets, errors = discover(root)
    aliases = registry(root).get('aliases', {})
    def fail(name, message):
        errors.append(f'{name}: {message}')

    def check_ref(name, ref, expected=None):
        if not isinstance(ref, str) or not ref:
            fail(name, f'无效引用 {ref!r}')
            return
        try:
            target = resolve(root, ref, aliases)
            if target.is_relative_to(root / 'archive'):
                fail(name, f'当前文档不能依赖封存材料 {ref}')
                return
            if not target.is_file():
                fail(name, f'引用不存在 {ref}')
                return
            if expected:
                target_data, target_body = read_asset(target)
                if target_data.get('asset_type') not in expected:
                    fail(name, f'引用类型错误 {ref}')
            else:
                target_body = target.read_text() if target.suffix == '.md' else ''
            if '#' in ref and target.suffix == '.md':
                anchor = unquote(ref.split('#', 1)[1])
                if anchor and anchor not in headings(target_body):
                    fail(name, f'锚点不存在 {ref}')
        except (ValueError, yaml.YAMLError, OSError) as exc:
            fail(name, f'引用无法解析 {ref}: {exc}')

    def walk(name, node):
        if isinstance(node, dict):
            for key, value in node.items():
                if key in REF_TYPES or key in PATH_KEYS:
                    for ref in value if isinstance(value, list) else [value]:
                        if ref is not None:
                            check_ref(name, ref, REF_TYPES.get(key))
                elif isinstance(value, (dict, list)):
                    walk(name, value)
        elif isinstance(node, list):
            for value in node:
                walk(name, value)

    def check_links(name, path, body):
        prose = re.sub(r'```.*?```', '', body, flags=re.S)
        for target in re.findall(r'\[[^\]]*\]\((<[^>]+>|[^)]+)\)', prose):
            target = target.strip('<>')
            if urlsplit(target).scheme:
                continue
            filename, sep, anchor = target.partition('#')
            local = ((path.parent / unquote(filename)).resolve() if filename else path)
            check_ref(name, str(local) + (sep + anchor if sep else ''))

    identities = set()
    for name, (path, data, body) in assets.items():
        for key in ['asset_type', 'slug', 'title', 'status', 'version']:
            if not data.get(key):
                fail(name, f'缺少 {key}')
        kind, slug = data.get('asset_type'), data.get('slug')
        if kind not in TYPES or not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', str(slug)):
            fail(name, '对象类型或 slug 不合法')
        is_experiment_plan = (kind == 'Experiment' and path.name in {'Plan.md', f'Plan-{slug}.md'}
                              and ((path.parent.parent == root / 'experiments'
                                    and path.parent.name == slug)
                                   or (path.parent.name == 'docs'
                                       and path.parent.parent in experiment_workspaces(root)
                                       and path.parent.parent.name == 'exp-' + str(slug))))
        if path.stem != f'{kind}-{slug}' and not is_experiment_plan:
            fail(name, '文件名与类型/slug 不一致')
        identity = (kind, slug)
        if identity in identities:
            fail(name, '同类型 slug 重复')
        identities.add(identity)
        if not isinstance(data.get('version'), str):
            fail(name, 'version 必须为字符串')
        if data.get('status') not in STATES.get(kind, set()):
            fail(name, '状态不合法')
        for key in FIELDS.get(kind, []):
            if key not in data:
                fail(name, '缺少对象字段 ' + key)
        walk(name, data)
        for section in SECTIONS.get(kind, []):
            if not re.search(r'^## ' + re.escape(section) + r'\s*$', body, re.M):
                fail(name, '缺少章节 ' + section)
        check_links(name, path, body)
        if kind == 'Paper':
            if any(key in data for key in ['reading_priority', 'coverage', 'relation']):
                fail(name, 'Claim 关系属性不能写成 Paper 全局属性')
            if data.get('status') == 'verified' and not data.get('verification_scope'):
                fail(name, 'verified 缺少核验范围')
            if not (data.get('url') or data.get('doi') or data.get('attachments')):
                fail(name, '论文缺少可追溯来源')
            if data.get('reproduction_status') not in {'not-attempted', 'partial', 'reproduced', 'failed'}:
                fail(name, '复现状态不合法')
        if kind == 'Claim':
            if data.get('assessment') not in {'pending', 'supported', 'refuted', 'inconclusive'}:
                fail(name, '缺少独立的证据评价')
            for link in data.get('paper_links', []):
                if link.get('reading_priority') not in {'critical', 'important', 'relevant', 'background'}:
                    fail(name, '论文阅读优先级不合法')
                if not all(link.get(key) for key in ['paper', 'relation', 'coverage', 'review_status']):
                    fail(name, '论文关联字段不完整')
            items = data.get('plan_items', [])
            plan = {item['slug']: item for item in items if item.get('slug')}
            if len(plan) != len(items):
                fail(name, '计划 slug 缺失或重复')
            def visit(slug, active):
                if slug in active:
                    raise ValueError('计划依赖成环')
                for dep in plan[slug].get('depends_on', []):
                    if dep not in plan:
                        raise ValueError('计划依赖不存在 ' + dep)
                    visit(dep, active | {slug})
            for slug, item in plan.items():
                if not all(key in item for key in ['title', 'purpose', 'status', 'depends_on',
                                                   'hypotheses', 'experiments', 'decisions']):
                    fail(name, '计划字段不完整 ' + slug)
                if item.get('status') not in {'proposed', 'planned', 'active', 'completed', 'superseded'}:
                    fail(name, '计划状态不合法 ' + slug)
                for ref in item.get('hypotheses', []):
                    check_ref(name, name + ref if ref.startswith('#') else ref, {'Claim'})
                try:
                    visit(slug, set())
                except ValueError as exc:
                    fail(name, str(exc))
        if kind == 'Decision' and data.get('status') == 'accepted':
            auth = data.get('authorization', {})
            if data.get('level') == 'objective-change' and not (auth.get('actor') == 'researcher' and auth.get('source')):
                fail(name, '重大调整缺少研究者授权来源')
        if kind == 'Experiment':
            for hypothesis in data.get('hypotheses', []):
                check_ref(name, hypothesis, {'Claim'})
            if data.get('mode') not in {'exploratory', 'confirmatory'}:
                fail(name, '缺少实验模式')
            if data.get('status') != 'draft' and not data.get('frozen_manifest'):
                fail(name, '非草案协议缺少冻结 manifest')
            if data.get('frozen_manifest'):
                try:
                    manifest_path = resolve(root, data['frozen_manifest'], aliases)
                    manifest = json.loads(manifest_path.read_text())
                    if manifest['protocol_version'] != data['version']:
                        fail(name, '冻结版本不一致')
                    for entry in manifest['files']:
                        snap = resolve(root, entry['snapshot'], {})
                        snap.relative_to(manifest_path.parent.resolve())
                        if digest(snap) != entry['sha256']:
                            fail(name, '冻结快照被修改 ' + entry['snapshot'])
                    frozen = resolve(root, manifest['protocol_snapshot'], {})
                    if canonical_protocol(data, body) != canonical_protocol(*read_asset(frozen)):
                        fail(name, '冻结后的协议内容发生变化')
                except (OSError, ValueError, KeyError) as exc:
                    fail(name, '冻结记录无效：' + str(exc))
        if kind == 'Run':
            required = ['experiment', 'protocol_version', 'protocol_manifest', 'git_commit',
                        'config_hash', 'dataset_snapshot', 'model_version', 'seed', 'timestamp',
                        'environment', 'raw_output_location', 'raw_output_sha256', 'exit_status']
            for key in required:
                if key not in data or (data[key] is None and key not in {'seed', 'raw_output_location', 'raw_output_sha256', 'exit_status'}):
                    fail(name, '运行字段缺失 ' + key)
            if not re.fullmatch(r'[0-9a-f]{40}|[0-9a-f]{64}', str(data.get('git_commit', ''))):
                fail(name, 'git_commit 不是完整提交哈希')
            if not re.fullmatch(r'[0-9a-f]{64}', str(data.get('config_hash', ''))):
                fail(name, 'config_hash 不是 SHA-256')
            try:
                experiment, _ = read_asset(resolve(root, data['experiment'], aliases))
                if experiment['version'] != data.get('protocol_version') or experiment.get('status') == 'draft':
                    fail(name, 'Run 未绑定已冻结的协议版本')
                if resolve(root, experiment['frozen_manifest'], aliases) != resolve(root, data['protocol_manifest'], aliases):
                    fail(name, 'Run 的冻结 manifest 与协议不一致')
            except (KeyError, ValueError, OSError) as exc:
                fail(name, '无法核对 Run 协议：' + str(exc))
            if data.get('status') != 'running':
                if data.get('exit_status') is None or not data.get('raw_output_location') or not data.get('raw_output_sha256'):
                    fail(name, '终态 Run 缺少退出状态或原始输出')
                else:
                    try:
                        if digest(resolve(root, data['raw_output_location'], aliases)) != data['raw_output_sha256']:
                            fail(name, '原始输出校验和不一致')
                    except OSError as exc:
                        fail(name, str(exc))
    # Briefs and specs are supporting documents, not indexed objects; still check their links.
    documents = list(root.rglob('*.md'))
    for workspace in experiment_workspaces(root):
        # Documents and model notes, not dependency trees or downloaded raw data.
        documents.extend(workspace.glob('*.md'))
        for folder in ['docs', 'ontologies', 'analysis', 'data/manifests', 'data/checks']:
            documents.extend((workspace / folder).rglob('*.md'))
    for path in sorted(documents):
        relative = Path(asset_ref(root, path))
        if any(part in {'archive', 'frozen'} for part in relative.parts):
            continue
        if relative.as_posix() not in assets:
            check_links(relative.as_posix(), path, path.read_text())
    for old in aliases:
        check_ref('aliases', old)
    return assets, errors


def freeze(root, ref):
    root = root.resolve()
    path = resolve(root, ref, {})
    workspace = workspace_for(root, path)
    if workspace is None:
        path.relative_to(root)
    data, body = read_asset(path)
    if data.get('asset_type') != 'Experiment' or data.get('status') != 'draft':
        raise ValueError('只能冻结 Experiment 草案')
    if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', str(data.get('slug', ''))):
        raise ValueError('非法 slug')
    if not re.fullmatch(r'[a-zA-Z0-9][a-zA-Z0-9._-]*', str(data.get('version', ''))):
        raise ValueError('非法版本')
    if any(not data.get(key) for key in ['claims', 'hypotheses', 'inputs']):
        raise ValueError('claims、hypotheses、inputs 必须非空')
    if re.search(r'\b(?:Pending|TODO|TBD)\b', body, re.I):
        raise ValueError('协议仍包含未完成标记')
    _, errors = validate(root)
    if errors:
        raise ValueError('冻结前检查失败：\n' + '\n'.join(errors))
    dest = (workspace / 'frozen' / data['version'] if workspace else
            path.parent / 'frozen' / data['version'] if path.name in {'Plan.md', f"Plan-{data['slug']}.md"}
            else root / 'experiments' / 'frozen' / data['slug'] / data['version'])
    if dest.exists():
        raise ValueError('冻结版本已存在，不可覆盖')
    sources = []
    for ref in data['inputs']:
        source = resolve(root, ref, {})
        # Snapshot paths must never contain '..' even when source refs do.
        if source.is_relative_to(root):
            relative = source.relative_to(root)
        elif workspace_for(root, source):
            relative = Path('workspace') / source.relative_to(root.parent)
        else:
            raise ValueError('输入不在研究根或受管理的实验目录内：' + ref)
        if not source.is_file():
            raise ValueError('输入不是文件：' + ref)
        sources.append((source, relative))
    dest.parent.mkdir(parents=True, exist_ok=True)
    stage = Path(tempfile.mkdtemp(prefix='.freeze-', dir=dest.parent))
    try:
        manifest_ref = asset_ref(root, dest / 'Manifest-protocol.json')
        frozen_data = dict(data, status='protocol-frozen', frozen_manifest=manifest_ref)
        write_asset(stage / path.name, frozen_data, body)
        files = [{'source': asset_ref(root, path),
                  'snapshot': asset_ref(root, dest / path.name),
                  'sha256': digest(stage / path.name)}]
        for source, relative in sources:
            target = stage / 'inputs' / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, target)
            files.append({'source': asset_ref(root, source),
                          'snapshot': asset_ref(root, dest / 'inputs' / relative),
                          'sha256': digest(target)})
        manifest = {'experiment': asset_ref(root, path),
                    'protocol_version': data['version'],
                    'timestamp': datetime.now(timezone.utc).isoformat(),
                    'protocol_snapshot': files[0]['snapshot'], 'files': files}
        (stage / 'Manifest-protocol.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n')
        stage.rename(dest)
        write_asset(path, frozen_data, body)
    finally:
        if stage.exists():
            shutil.rmtree(stage)
    return manifest_ref


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=['check', 'index', 'freeze'])
    parser.add_argument('root', type=Path)
    parser.add_argument('experiment', nargs='?')
    args = parser.parse_args()
    root = args.root.resolve()
    if not root.is_dir():
        parser.error('研究根目录不存在')
    try:
        if args.command == 'freeze':
            if not args.experiment:
                parser.error('freeze 需要 Experiment 路径')
            print(freeze(root, args.experiment))
            return 0
        assets, errors = validate(root)
        if errors:
            print('\n'.join(errors), file=sys.stderr)
            return 1
        if args.command == 'index':
            records = [{'path': name, **{key: data.get(key) for key in ['asset_type', 'slug', 'title', 'status']}}
                       for name, (_, data, _) in sorted(assets.items())]
            result = {'schema_version': '1', 'generated_by': 'research-assets/manage_assets.py',
                      'aliases': registry(root).get('aliases', {}), 'assets': records}
            (root / 'Registry-assets.yaml').write_text(yaml.safe_dump(result, allow_unicode=True, sort_keys=False))
        print(f'通过：{len(assets)} 个资产；' + ('索引已重建。' if args.command == 'index' else '结构、引用和已有冻结记录检查完成。'))
        return 0
    except (OSError, ValueError, KeyError, TypeError, yaml.YAMLError) as exc:
        print(str(exc), file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
