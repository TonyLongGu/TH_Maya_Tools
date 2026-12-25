# -*- coding:utf-8 -*-
"""核心的 UI 邊界及進度生命週期，可直接用 Python 執行。"""
import ast
from contextlib import contextmanager
from pathlib import Path
import runpy
import unittest


RIG = Path(__file__).resolve().parents[1] / 'thRigToolsFiles' / 'rig'


class CoreBoundaryTests(unittest.TestCase):
    def test_core_modules_do_not_import_window_or_widget_layers(self):
        files = [RIG / '_boot.py', RIG / '_progress_api.py', *RIG.glob('core*.py')]
        for path in files:
            for node in ast.walk(ast.parse(path.read_text(encoding='utf-8'))):
                names = []
                if isinstance(node, ast.Import):
                    names = [item.name for item in node.names]
                elif isinstance(node, ast.ImportFrom):
                    names = [node.module or '', *(item.name for item in node.names)]
                for name in names:
                    self.assertFalse(
                        {'ui', '_host_ui', 'OpenMayaUI', 'mayaMixin',
                         'QtWidgets', 'PySide6', 'PySide2'} & set(name.split('.')),
                        f'{path.name}:{node.lineno}: {name}')
                if isinstance(node, ast.Name):
                    self.assertNotIn(node.id, ('ThUiMain', 'ThUiProgressBar', 'ThInitUi', 'QtWidgets'),
                                     f'{path.name}:{node.lineno}')

    def test_progress_events_and_nested_scope_are_restored_on_failure_or_cancel(self):
        api = runpy.run_path(str(RIG / '_progress_api.py'))
        operation = api['_progressOperationF']
        use = api['_useProgressF']
        events = []

        class Reporter:
            def start(self, index, label, maximum):
                events.append(('start', index, label, maximum))

            def step(self, index, label=None):
                events.append(('step', index, label))

        @contextmanager
        def present(size):
            events.append(('open', size))
            try:
                yield Reporter()
            finally:
                events.append(('close', size))

        def advance(size):
            with operation(size) as reporter:
                reporter.start(0, 'stage', 2)
                reporter.step(0)

        advance(1)
        self.assertEqual(events, [])
        with use(present):
            with self.assertRaisesRegex(RuntimeError, 'Maya operation failed'):
                with operation(3) as reporter:
                    reporter.start(1, 'weights', 2)
                    raise RuntimeError('Maya operation failed')
            with self.assertRaises(KeyboardInterrupt):
                with use(None), operation(2):
                    raise KeyboardInterrupt()
            advance(1)
        advance(2)
        self.assertEqual(events, [
            ('open', 3), ('start', 1, 'weights', 2), ('close', 3),
            ('open', 1), ('start', 0, 'stage', 2), ('step', 0, None), ('close', 1),
        ])


if __name__ == '__main__':
    unittest.main(verbosity=2)
