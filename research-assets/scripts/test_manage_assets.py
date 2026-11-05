"""Behavior checks use isolated synthetic assets; they are not ATE experiments."""
import json
import tempfile
import unittest
from pathlib import Path

import yaml

import manage_assets as assets


class AssetWorkflowTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.overview = self.put('Overview-test-program.md', 'Overview',
                                 'test-program', 'active', active_claims=[], decisions=[])
        body = '\n'.join('## ' + section + '\n内容\n' for section in assets.SECTIONS['Claim'])
        body += '\n### testable-hypothesis\n可独立判定的假设。\n'
        self.claim = self.put('claims/Claim-test-effect.md', 'Claim', 'test-effect',
            'investigating', body=body, objective='Overview-test-program.md',
            assessment='pending', related_claims=[], paper_links=[], plan_items=[],
            experiments=[], evidence=[], decisions=[])
        self.config = self.root / 'experiments/Config-test-input.json'
        self.config.parent.mkdir(parents=True, exist_ok=True)
        self.config.write_text('{"fixed": true}\n')
        self.protocol = self.put('experiments/Experiment-test-comparison.md', 'Experiment',
            'test-comparison', 'draft', body='## 独立比较\n固定输入与独立程序判定。\n',
            claims=['claims/Claim-test-effect.md'],
            hypotheses=['claims/Claim-test-effect.md#testable-hypothesis'],
            mode='exploratory', inputs=['experiments/Config-test-input.json'])

    def put(self, ref, kind, slug, status, body='## 内容\n已记录。\n', **extra):
        path = self.root / ref
        path.parent.mkdir(parents=True, exist_ok=True)
        assets.write_asset(path, dict(asset_type=kind, slug=slug, title='临时校验资料',
                                     status=status, version='1.0', **extra), body)
        return path

    def assert_valid(self):
        self.assertEqual(assets.validate(self.root)[1], [])

    def test_experiment_folder_supports_plan_and_linked_documents(self):
        target = self.root / 'experiments/test-comparison/Plan.md'
        target.parent.mkdir()
        self.protocol.rename(target)
        (target.parent / 'Design.md').write_text('# 设计\n[计划](Plan.md)\n')
        implementation = target.parent / 'Implement.md'
        implementation.write_text('# 实施\n[计划](Plan.md)\n')
        (target.parent / 'Result.md').write_text('# 结果\n尚未运行。\n')
        self.assert_valid()
        discovered, errors = assets.discover(self.root)
        self.assertEqual(errors, [])
        self.assertIn('experiments/test-comparison/Plan.md', discovered)
        self.assertNotIn('experiments/test-comparison/Implement.md', discovered)
        manifest = assets.freeze(self.root, 'experiments/test-comparison/Plan.md')
        self.assertTrue(manifest.startswith('experiments/test-comparison/frozen/1.0/'))
        self.assert_valid()
        implementation.write_text('[缺失](missing.md)\n')
        self.assertTrue(assets.validate(self.root)[1])

    def test_claim_support_is_not_an_asset_but_links_are_checked(self):
        support = self.root / 'claims/support/Design-shared.md'
        support.parent.mkdir()
        support.write_text('# 共享设计\n[主张](../Claim-test-effect.md)\n')
        self.assert_valid()
        discovered, errors = assets.discover(self.root)
        self.assertEqual(errors, [])
        self.assertNotIn('claims/support/Design-shared.md', discovered)
        support.write_text('[缺失](missing.md)\n')
        self.assertTrue(assets.validate(self.root)[1])

    def test_named_experiment_documents_freeze_and_track_design(self):
        item = self.root / 'experiments/test-comparison'
        item.mkdir()
        plan = item / 'Plan-test-comparison.md'
        self.protocol.rename(plan)
        design = item / 'Design-test-comparison.md'
        design.write_text('# 设计\n固定方法。\n')
        (item / 'Implement-test-comparison.md').write_text('# 实施\n')
        result = item / 'Result-test-comparison.md'
        result.write_text('# 结果\n[计划](Plan-test-comparison.md)\n')
        data, body = assets.read_asset(plan)
        data['inputs'].append(design.relative_to(self.root).as_posix())
        assets.write_asset(plan, data, body)
        self.assert_valid()
        manifest = assets.freeze(self.root, plan.relative_to(self.root).as_posix())
        self.assertTrue(manifest.startswith('experiments/test-comparison/frozen/1.0/'))
        self.assert_valid()
        frozen = json.loads((self.root / manifest).read_text())
        self.assertTrue(any(f['source'].endswith('Design-test-comparison.md') for f in frozen['files']))
        result.write_text('[缺失](missing.md)\n')
        self.assertTrue(assets.validate(self.root)[1])

    def test_named_plan_must_match_slug(self):
        item = self.root / 'experiments/test-comparison'
        item.mkdir()
        self.protocol.rename(item / 'Plan-wrong-name.md')
        self.assertTrue(any('文件名与类型/slug' in e for e in assets.validate(self.root)[1]))

    def test_freeze_preserves_input_and_refuses_overwrite(self):
        manifest_ref = assets.freeze(self.root, 'experiments/Experiment-test-comparison.md')
        manifest = json.loads((self.root / manifest_ref).read_text())
        self.assertEqual(manifest['protocol_version'], '1.0')
        # Working input may evolve without overwriting the frozen input.
        self.config.write_text('{"fixed": false}\n')
        self.assert_valid()
        snapshot = self.root / manifest['files'][1]['snapshot']
        self.assertEqual(json.loads(snapshot.read_text()), {'fixed': True})
        with self.assertRaises(ValueError):
            assets.freeze(self.root, 'experiments/Experiment-test-comparison.md')
        snapshot.write_text('changed')
        self.assertTrue(any('快照被修改' in error for error in assets.validate(self.root)[1]))

    def test_protocol_body_change_detected_but_status_can_progress(self):
        assets.freeze(self.root, 'experiments/Experiment-test-comparison.md')
        data, body = assets.read_asset(self.protocol)
        data['status'] = 'running'
        assets.write_asset(self.protocol, data, body)
        self.assert_valid()
        assets.write_asset(self.protocol, data, body + '\n改变主要比较。\n')
        self.assertTrue(any('协议内容发生变化' in error for error in assets.validate(self.root)[1]))

    def test_unfinished_protocol_and_missing_input_cannot_freeze(self):
        data, body = assets.read_asset(self.protocol)
        assets.write_asset(self.protocol, data, body + '\nPending\n')
        with self.assertRaises(ValueError):
            assets.freeze(self.root, 'experiments/Experiment-test-comparison.md')
        assets.write_asset(self.protocol, data, body)
        self.config.unlink()
        with self.assertRaises(ValueError):
            assets.freeze(self.root, 'experiments/Experiment-test-comparison.md')

    def test_finished_run_requires_output_and_checks_digest(self):
        manifest = assets.freeze(self.root, 'experiments/Experiment-test-comparison.md')
        output = self.root / 'experiments/Output-test-log.txt'
        output.write_text('actual temporary failure log\n')
        data = dict(asset_type='Run', slug='test-failure', title='临时失败运行',
            status='failed', version='1.0', experiment='experiments/Experiment-test-comparison.md',
            protocol_version='1.0', protocol_manifest=manifest, git_commit='a' * 40,
            config_hash=assets.digest(self.config), dataset_snapshot='synthetic-fixture',
            model_version='not-applicable', seed=None, timestamp='2026-11-01T00:00:00Z',
            environment={'purpose': 'isolated-tool-check'}, raw_output_location=output.relative_to(self.root).as_posix(),
            raw_output_sha256=assets.digest(output), exit_status=1)
        run = self.root / 'experiments/runs/Run-test-failure.json'
        run.parent.mkdir()
        run.write_text(json.dumps(data))
        self.assert_valid()
        output.write_text('modified')
        self.assertTrue(any('原始输出校验和不一致' in e for e in assets.validate(self.root)[1]))
        data['raw_output_location'] = None
        run.write_text(json.dumps(data))
        self.assertTrue(any('终态 Run 缺少' in e for e in assets.validate(self.root)[1]))

    def test_missing_reference_and_plan_cycle_detected(self):
        data, body = assets.read_asset(self.claim)
        data['related_claims'] = ['claims/Claim-does-not-exist.md']
        def item(slug, dep):
            return dict(slug=slug, title='临时工作', purpose='检查依赖', status='planned',
                        depends_on=[dep], hypotheses=[], experiments=[], decisions=[])
        data['plan_items'] = [item('first-task', 'second-task'), item('second-task', 'first-task')]
        assets.write_asset(self.claim, data, body)
        errors = assets.validate(self.root)[1]
        self.assertTrue(any('引用不存在' in error for error in errors))
        self.assertTrue(any('依赖成环' in error for error in errors))

    def test_compact_tables_roundtrip_and_duplicate_fields_rejected(self):
        data, body = assets.read_asset(self.claim)
        data['source_refs'] = [{'path': 'a|b', 'locator': '首行\n`代码` & <说明>',
                                'verification': 'imported-not-reverified'}]
        assets.write_asset(self.claim, data, body)
        restored, body = assets.read_asset(self.claim)
        self.assertEqual(restored, data)
        header = yaml.safe_load(self.claim.read_text().split('---', 2)[1])
        self.assertNotIn('plan_items', header)
        self.assertIn('<!-- asset-table:plan_items -->', body)
        first = self.claim.read_text()
        assets.write_asset(self.claim, restored, body)
        self.assertEqual(self.claim.read_text(), first)
        self.claim.write_text(first.replace('assessment: pending',
                                           'assessment: pending\nplan_items: []'))
        with self.assertRaisesRegex(ValueError, '同时维护'):
            assets.read_asset(self.claim)

    def test_frozen_body_record_change_detected(self):
        assets.freeze(self.root, 'experiments/Experiment-test-comparison.md')
        data, body = assets.read_asset(self.protocol)
        data['inputs'] = []
        assets.write_asset(self.protocol, data, body)
        self.assertTrue(any('协议内容发生变化' in e for e in assets.validate(self.root)[1]))

    def test_alias_resolves_historical_reference(self):
        data, body = assets.read_asset(self.overview)
        data['slug'] = 'renamed-program'
        new = self.overview.with_name('Overview-renamed-program.md')
        assets.write_asset(new, data, body)
        self.overview.unlink()
        (self.root / 'Registry-assets.yaml').write_text(yaml.safe_dump({
            'aliases': {'Overview-test-program.md': 'Overview-renamed-program.md'}}))
        self.assert_valid()

    def test_root_overview_discovered_and_supplemental_documents_checked(self):
        (self.root / 'archive').mkdir()
        (self.root / 'archive/Claim-old-content.md').write_text('封存原文，无 frontmatter。')
        briefs = self.root / 'literature/briefs'
        briefs.mkdir(parents=True)
        brief = briefs / 'historical-reading.md'
        brief.write_text('[当前总览](../../Overview-test-program.md)')
        (self.root / 'Spec-local-rules.md').write_text('# 当前规范\n')
        found, errors = assets.validate(self.root)
        self.assertEqual(errors, [])
        self.assertIn('Overview-test-program.md', found)
        self.assertEqual(len(found), 3)
        brief.write_text('[缺失文档](missing-document.md)')
        self.assertTrue(any('引用不存在' in e for e in assets.validate(self.root)[1]))

    def test_current_documents_cannot_depend_on_archived_material(self):
        (self.root / 'archive').mkdir()
        (self.root / 'archive/retired-document.md').write_text('# 封存内容\n')
        data, body = assets.read_asset(self.claim)
        data['source_refs'] = [{'path': 'archive/retired-document.md'}]
        assets.write_asset(self.claim, data, body)
        self.assertTrue(any('不能依赖封存材料' in e for e in assets.validate(self.root)[1]))

    def make_workspace(self):
        project = self.root
        docs = project / 'docs'
        docs.mkdir()
        for child in list(project.iterdir()):
            if child != docs:
                child.rename(docs / child.name)
        self.root = docs
        workspace = project / 'exp-test-comparison'
        (workspace / 'docs').mkdir(parents=True)
        (workspace / 'configs').mkdir()
        self.protocol = workspace / 'docs/Plan.md'
        (docs / 'experiments/Experiment-test-comparison.md').rename(self.protocol)
        self.config = workspace / 'configs/input.json'
        self.config.write_text('{"fixed":true}\n')
        self.design = workspace / 'docs/Design.md'
        self.design.write_text('# 设计\n固定机制。\n')
        data, body = assets.read_asset(self.protocol)
        data['inputs'] = [assets.asset_ref(docs, self.config), assets.asset_ref(docs, self.design)]
        assets.write_asset(self.protocol, data, body)
        (workspace / 'README.md').write_text('[协议](docs/Plan.md)\n')
        return workspace

    def test_root_workspace_discovery_index_references_and_supporting_links(self):
        workspace = self.make_workspace()
        self.assert_valid()
        found, _ = assets.discover(self.root)
        self.assertIn('../exp-test-comparison/docs/Plan.md', found)
        self.assertNotIn('../exp-test-comparison/docs/Design.md', found)
        (self.root / 'Registry-assets.yaml').write_text(yaml.safe_dump({'aliases': {
            'experiments/Experiment-test-comparison.md': '../exp-test-comparison/docs/Plan.md'}}))
        self.assert_valid()
        (workspace / 'README.md').write_text('[缺失](missing.md)\n')
        self.assertTrue(any('引用不存在' in e for e in assets.validate(self.root)[1]))

    def test_workspace_freeze_and_failed_run_preserve_hash_checks(self):
        workspace = self.make_workspace()
        manifest_ref = assets.freeze(self.root, '../exp-test-comparison/docs/Plan.md')
        self.assertEqual(manifest_ref, '../exp-test-comparison/frozen/1.0/Manifest-protocol.json')
        manifest_path = self.root / manifest_ref
        manifest = json.loads(manifest_path.read_text())
        for entry in manifest['files']:
            self.assertTrue((self.root / entry['snapshot']).resolve().is_relative_to(manifest_path.parent.resolve()))
        self.assert_valid()
        log = workspace / 'runs/failed/output.txt'
        log.parent.mkdir(parents=True)
        log.write_text('failure retained\n')
        run = workspace / 'runs/Run-failure.json'
        run.write_text(json.dumps(dict(asset_type='Run', slug='failure', title='失败',
            status='failed', version='1.0', experiment='../exp-test-comparison/docs/Plan.md',
            protocol_version='1.0', protocol_manifest=manifest_ref, git_commit='a'*40,
            config_hash=assets.digest(self.config), dataset_snapshot='synthetic',
            model_version='not-applicable', seed=None, timestamp='2026-11-05T00:00:00Z',
            environment={}, raw_output_location=assets.asset_ref(self.root, log),
            raw_output_sha256=assets.digest(log), exit_status=1)))
        self.assert_valid()
        log.write_text('modified')
        self.assertTrue(any('原始输出校验和不一致' in e for e in assets.validate(self.root)[1]))
        snapshot = self.root / manifest['files'][1]['snapshot']
        snapshot.write_text('changed')
        self.assertTrue(any('快照被修改' in e for e in assets.validate(self.root)[1]))

    def test_workspace_slug_mismatch_and_outside_input_rejected(self):
        workspace = self.make_workspace()
        data, body = assets.read_asset(self.protocol)
        data['slug'] = 'wrong-slug'
        assets.write_asset(self.protocol, data, body)
        self.assertTrue(any('文件名与类型/slug' in e for e in assets.validate(self.root)[1]))
        data['slug'] = 'test-comparison'
        outside = self.root.parent / 'unmanaged.txt'
        outside.write_text('outside managed inputs')
        data['inputs'].append('../unmanaged.txt')
        assets.write_asset(self.protocol, data, body)
        with self.assertRaisesRegex(ValueError, '输入不在研究根'):
            assets.freeze(self.root, '../exp-test-comparison/docs/Plan.md')


if __name__ == '__main__':
    unittest.main()
