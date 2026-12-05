from mlc import utils
import os
import tempfile
from utils import *

def preprocess(i):

    os_info = i['os_info']

    env = i['env']

    meta = i['meta']

    automation = i['automation']
    q = '"' if os_info['platform'] == 'windows' else "'"

    quiet = (env.get('MLC_QUIET', False) == 'yes')


    if is_true(env.get('MLC_GO_PDF_WITH_ANSWERS')):
       env['MLC_GO_HTML_FILE_NAME'] = env['MLC_GO_HTML_FILE_NAME'].replace(".html", "_with_answers.html")
       env['MLC_GO_PDF_NAME'] = env['MLC_GO_PDF_NAME'].replace(".pdf", "_with_answers.pdf")

    css_rules = [
        '.common-data-repeat { display: none !important; }',
        '.common-data-reference { display: block !important; }',
    ]
    suffixes = []
    if is_true(env.get('MLC_GO_PDF_NO_NOTES')):
        css_rules.append('.category-intro { display: none !important; }')
        suffixes.append('no-notes')
    if is_true(env.get('MLC_GO_PDF_PAGE_BREAK_QUESTIONS')):
        css_rules.append('.question { page-break-before: always !important; }')
        suffixes.append('per-question')

    env['MLC_ROOT_PATH'] = env.get('MLC_GO_PDFS_HTML_ROOT', os.path.join(os.path.expanduser("~"), "go_books"))
    env['MLC_PDF_PATH'] = env['MLC_GO_PDFS_OUT']

    html_file_path = env.get('MLC_HTML_FILE_PATH', os.path.join(env['MLC_ROOT_PATH'], env['MLC_GO_HTML_FOLDER_NAME'], env['MLC_GO_HTML_FILE_NAME']))

    if not os.path.exists(html_file_path):
        return {'return': 1, 'error': f"""File {html_file_path} is not existing. Please provide a valid path for the input HTML file"""}

    css_option = ''
    if css_rules:
        with tempfile.NamedTemporaryFile(mode='w', suffix='.css', encoding='utf-8', delete=False) as css_file:
            css_file.write('\n'.join(css_rules))
            env['MLC_GO_PDF_CSS_PATH'] = css_file.name
        css_option = f"--user-style-sheet {q}{css_file.name}{q}"
        if suffixes:
            env['MLC_GO_PDF_NAME'] = env['MLC_GO_PDF_NAME'].replace('.pdf', '_' + '_'.join(suffixes) + '.pdf')

    cmd = f"""wkhtmltopdf --javascript-delay {env['MLC_GO_PDF_JS_DELAY']} -T 20mm -B 20mm --header-spacing 6   --title {q}{env['MLC_GO_PDF_TITLE']}{q} --no-stop-slow-scripts   --load-error-handling ignore  --enable-local-file-access {css_option}  toc  {q}{html_file_path}{q}  --enable-toc-back-links --zoom {env['MLC_GO_PDF_SCALE']}   {q}{os.path.join(env['MLC_PDF_PATH'],env['MLC_GO_PDF_NAME'])}{q} """

    env['MLC_RUN_CMD'] = cmd

    return {'return':0}

def postprocess(i):

    env = i['env']
    out_file_path = os.path.join(env['MLC_PDF_PATH'],env['MLC_GO_PDF_NAME'])
    print(f"""PDF file generated at {out_file_path}""")

    env['MLC_PDF_FILE_PATH'] = out_file_path

    return {'return':0}
