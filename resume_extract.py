import os
from pathlib import Path

path = Path(__file__).resolve().parent.parent / 'Manas_Chaurasia_Resume.pdf'
print('path:', path)
print('exists:', path.exists())
try:
    import PyPDF2
except ImportError:
    print('PyPDF2 not installed')
    raise

with path.open('rb') as f:
    reader = PyPDF2.PdfReader(f)
    print('pages:', len(reader.pages))
    text = []
    for page in reader.pages:
        extracted = page.extract_text()
        text.append(extracted or '')
    text = '\n'.join(text)
    print(text[:2000])
