"""Re-extract all original plates from a local copy of arXiv:1706.03762v7."""
from pathlib import Path
import argparse
import shutil
import fitz

# Coordinates in PDF points from the top left. Exclude the separately typeset captions.
PLATES = {
    'figure-1': (3, (192, 68, 420, 398), 500),
    'figure-2': (4, (140, 67, 474, 271), 500),
    'figure-3': (13, (108, 92, 508, 307), 360),
    'figure-4': (14, (109, 161, 510, 609), 360),
    'figure-5': (15, (109, 176, 510, 596), 360),
    'table-1': (6, (114, 109, 498, 191), 300),
    'table-2': (8, (126, 93, 486, 248), 300),
    'table-3': (9, (104, 125, 513, 389), 300),
    'table-4': (10, (141, 92, 471, 241), 300),
}


def extract(doc, out):
    if len(doc) != 15 or 'arXiv:1706.03762v7' not in doc[0].get_text():
        raise ValueError('Expected the 15-page arXiv:1706.03762v7 PDF')
    for name, (page, clip, dpi) in PLATES.items():
        label = name.replace('-', ' ').capitalize() + ':'
        if label not in doc[page-1].get_text():
            raise ValueError(f'{label} not found on page {page}')
        pix = doc[page-1].get_pixmap(clip=clip, dpi=dpi, alpha=False, annots=False)
        pix.pil_save(str(out/(name+'.webp')), format='WEBP', lossless=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pdf', type=Path)
    parser.add_argument('output', type=Path, help='Use a separate working directory')
    parser.add_argument('--include-text', action='store_true', help='Kept for compatibility. The full text is always included.')
    args = parser.parse_args()
    base = Path(__file__).resolve().parent
    if args.output.resolve() == base:
        parser.error('Choose a directory outside examples')
    args.output.mkdir(parents=True, exist_ok=True)
    with fitz.open(args.pdf) as pdf:
        extract(pdf, args.output)
    shutil.copyfile(base/'paper.json', args.output/'paper.json')
