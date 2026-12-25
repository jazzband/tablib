"""Exercise registry entry points without first resolving Dataset or Databook."""

import inspect
import subprocess
import sys
import textwrap
import unittest

from tablib import Databook, Dataset
from tablib.formats import ImportExportBookDescriptor, ImportExportSetDescriptor


class RegistryImportTests(unittest.TestCase):
    def run_in_fresh_process(self, code):
        result = subprocess.run(
            [sys.executable, '-c', textwrap.dedent(code)],
            capture_output=True,
            text=True,
            timeout=30,
        )
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_builtin_format_lookup_before_dataset_access(self):
        for statement in (
            'import tablib; from tablib.formats import registry',
            'from tablib.formats import registry',
        ):
            with self.subTest(statement=statement):
                self.run_in_fresh_process(statement + '\n' + textwrap.dedent('''\
                    for name in ('csv', 'json', 'tsv'):
                        assert registry.get_format(name).title == name
                '''))

    def test_builtin_format_iteration_before_dataset_access(self):
        for statement in (
            'import tablib; from tablib.formats import registry',
            'from tablib.formats import registry',
        ):
            with self.subTest(statement=statement):
                self.run_in_fresh_process(statement + '\n' + textwrap.dedent('''\
                    names = {format.title for format in registry.formats()}
                    assert {'csv', 'json', 'tsv'} <= names, names
                '''))

    @unittest.skipUnless(sys.version_info >= (3, 15), 'Requires lazy imports on Python 3.15+')
    def test_import_and_iterator_creation_preserve_lazy_loading(self):
        self.run_in_fresh_process('''\
            import sys
            import tablib
            assert 'tablib.core' not in sys.modules
            from tablib.formats import registry
            formats = registry.formats()
            assert 'tablib.core' not in sys.modules
            assert registry.get_format('csv').title == 'csv'
            assert 'tablib.core' in sys.modules
            for name in ('tablib.formats._xlsx', 'tablib.formats._df', 'tablib.formats._yaml'):
                assert name not in sys.modules, name
        ''')

    def test_custom_registration_is_preserved(self):
        self.run_in_fresh_process('''\
            from tablib.formats import registry
            from tablib.formats._csv import CSVFormat

            class CustomCSV(CSVFormat):
                title = 'custom_csv'

            custom = CustomCSV()
            registry.register('custom_csv', custom)
            assert registry.get_format('custom_csv') is custom
            assert custom in list(registry.formats())
        ''')


class FormatDescriptorTests(unittest.TestCase):
    def test_class_attribute_access_returns_descriptor(self):
        for fmt_name in ('csv', 'dbf', 'json'):
            with self.subTest(cls='Dataset', fmt=fmt_name):
                desc = Dataset.__dict__[fmt_name]
                self.assertIsInstance(desc, ImportExportSetDescriptor)
                self.assertIs(getattr(Dataset, fmt_name), desc)
                self.assertTrue(hasattr(Dataset, fmt_name))
                self.assertIs(desc.__get__(None), desc)

        for fmt_name in ('json', 'csv'):
            with self.subTest(cls='Databook', fmt=fmt_name):
                desc = Databook.__dict__[fmt_name]
                self.assertIsInstance(desc, ImportExportBookDescriptor)
                self.assertIs(getattr(Databook, fmt_name), desc)
                self.assertTrue(hasattr(Databook, fmt_name))
                self.assertIs(desc.__get__(None), desc)

    def test_inspect_getmembers_succeeds_for_dataset_and_databook(self):
        dataset_members = dict(inspect.getmembers(Dataset))
        self.assertIs(dataset_members['csv'], Dataset.__dict__['csv'])
        self.assertIs(dataset_members['dbf'], Dataset.__dict__['dbf'])

        databook_members = dict(inspect.getmembers(Databook))
        self.assertIs(databook_members['json'], Databook.__dict__['json'])

    def test_class_introspection_preserves_lazy_format_loading(self):
        result = subprocess.run(
            [
                sys.executable,
                '-c',
                textwrap.dedent('''\
                    import inspect
                    import sys
                    from tablib import Databook, Dataset

                    assert hasattr(Dataset, 'dbf')
                    assert Dataset.dbf is Dataset.__dict__['dbf']
                    assert Databook.dbf is Databook.__dict__['dbf']
                    dict(inspect.getmembers(Dataset))
                    dict(inspect.getmembers(Databook))

                    for mod in (
                        'tablib.formats._dbf',
                        'tablib.formats._html',
                        'tablib.formats._xlsx',
                        'tablib.formats._yaml',
                    ):
                        assert mod not in sys.modules, f'{mod} was eagerly imported'
                '''),
            ],
            capture_output=True,
            text=True,
            timeout=30,
        )
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_instance_access_exports_and_imports(self):
        dataset = Dataset((1, 2), headers=('a', 'b'))
        exported_csv = dataset.csv
        reloaded = Dataset()
        reloaded.csv = exported_csv
        self.assertEqual(reloaded.headers, ['a', 'b'])
        self.assertEqual(reloaded[0], ('1', '2'))

        book = Databook((dataset,))
        exported_json = book.json
        reloaded_book = Databook()
        reloaded_book.json = exported_json
        self.assertEqual(reloaded_book.size, 1)
        self.assertEqual(reloaded_book.sheets()[0].headers, ['a', 'b'])
