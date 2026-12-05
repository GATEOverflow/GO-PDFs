import importlib.util
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import types
import unittest
from unittest.mock import patch


def load_customize():
    mlc = types.ModuleType('mlc')
    mlc.utils = types.ModuleType('mlc.utils')
    utils = types.ModuleType('utils')
    utils.is_true = lambda value: str(value).lower() in ('yes', 'on', 'true', '1')
    spec = importlib.util.spec_from_file_location('pdf_customize', Path(__file__).with_name('customize.py'))
    module = importlib.util.module_from_spec(spec)
    with patch.dict(sys.modules, {'mlc': mlc, 'utils': utils}):
        spec.loader.exec_module(module)
    return module


@unittest.skipUnless(shutil.which('wkhtmltopdf') and shutil.which('pdftotext'), 'PDF tools required')
class PdfStyleTest(unittest.TestCase):
    def test_pdf_variants(self):
        customize = load_customize()
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory, 'source.html')
            source.write_text('<html><body><div class="category-intro">UNIQUE NOTES</div>'
                              '<div class="question"><p>SHARED PASSAGE</p>FIRST QUESTION</div>'
                              '<div class="question"><div class="common-data-reference" style="display:none">SEE FIRST</div>'
                              '<div class="common-data-repeat"><p>SHARED PASSAGE</p></div>SECOND QUESTION</div>'
                              '</body></html>', encoding='utf-8')
            for no_notes, page_break in ((False, False), (True, False), (False, True), (True, True)):
                with self.subTest(no_notes=no_notes, page_break=page_break):
                    env = {
                        'MLC_GO_HTML_FOLDER_NAME': 'test',
                        'MLC_GO_HTML_FILE_NAME': 'source.html',
                        'MLC_GO_PDF_NAME': 'book.pdf',
                        'MLC_GO_PDFS_OUT': directory,
                        'MLC_HTML_FILE_PATH': str(source),
                        'MLC_GO_PDF_JS_DELAY': '1',
                        'MLC_GO_PDF_TITLE': 'Test',
                        'MLC_GO_PDF_SCALE': '1',
                        'MLC_GO_PDF_NO_NOTES': 'yes' if no_notes else 'no',
                        'MLC_GO_PDF_PAGE_BREAK_QUESTIONS': 'yes' if page_break else 'no',
                    }
                    result = customize.preprocess({'os_info': {'platform': 'linux'}, 'env': env,
                                                   'meta': {}, 'automation': None})
                    self.assertEqual(result['return'], 0)
                    subprocess.run(['bash', str(Path(__file__).with_name('run.sh'))],
                                   env={**os.environ, **env}, check=True, stdout=subprocess.DEVNULL,
                                   stderr=subprocess.DEVNULL)
                    text = subprocess.check_output(['pdftotext', str(Path(directory, env['MLC_GO_PDF_NAME'])), '-'], text=True)
                    self.assertEqual('UNIQUE NOTES' not in text, no_notes)
                    self.assertEqual(text.count('SHARED PASSAGE'), 1)
                    self.assertIn('SEE FIRST', text)
                    pages = text.split('\f')
                    first = next(index for index, page in enumerate(pages) if 'FIRST QUESTION' in page)
                    second = next(index for index, page in enumerate(pages) if 'SECOND QUESTION' in page)
                    self.assertEqual(first != second, page_break)
                    self.assertEqual('no-notes' in env['MLC_GO_PDF_NAME'], no_notes)
                    self.assertEqual('per-question' in env['MLC_GO_PDF_NAME'], page_break)
                    self.assertFalse(Path(env['MLC_GO_PDF_CSS_PATH']).exists())


if __name__ == '__main__':
    unittest.main()