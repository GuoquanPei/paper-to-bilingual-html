"""Rebuild the scholarly excerpt from a local copy of arXiv:1706.03762v7."""
import argparse
import json
import re
from pathlib import Path

import fitz

# PDF points from the top left. Keep original labels, subfigures and arrows together.
FIGURES = {
    '1': (3, (192, 68, 420, 398), (205, 402, 410, 419)),
    '2': (4, (140, 67, 474, 271), (105, 273, 507, 298)),
}

# The two regions at the page break form one paragraph. Omit the unrelated footnote.
PASSAGES = {
    '1': [
        ([(3, 433, 470)],
         'Transformer 采用了这一总体架构。如图 1 所示，左侧的编码器和右侧的解码器均由自注意力层和逐位置全连接层堆叠而成。'),
    ],
    '3.2.1': [
        ([(4, 368, 415)],
         '我们将所采用的这种注意力机制称为“缩放点积注意力”（图 2）。输入包括维度为 d<sub>k</sub> 的查询和键，以及维度为 d<sub>v</sub> 的值。我们计算查询与各个键的点积，将每个点积除以 √d<sub>k</sub>，再应用 softmax 函数，得到各个值的权重。'),
        ([(4, 417, 453)],
         '在实际计算中，我们将一组查询组成矩阵 Q，同时对这些查询计算注意力函数。键和值也分别组成矩阵 K 和 V。输出矩阵的计算公式为'),
    ],
    '3.2.2': [
        ([(4, 647, 695), (5, 72, 97)],
         '我们发现，与直接对维度均为 d<sub>model</sub> 的键、值和查询计算一次注意力相比，采用 h 组不同的、通过学习得到的线性投影，分别将查询、键和值映射到 d<sub>k</sub>、d<sub>k</sub> 和 d<sub>v</sub> 维空间，效果更好。随后，我们对投影得到的各组查询、键和值并行计算注意力，得到各组 d<sub>v</sub> 维的输出值。将这些输出值拼接后再做一次投影，即得到最终的输出值，如图 2 所示。'),
        ([(5, 99, 125)],
         '多头注意力使模型能够同时关注不同位置上来自不同表示子空间的信息。仅使用单个注意力头时，求平均会削弱这种能力。'),
    ],
}


def region(doc, page, rect):
    return ' '.join(doc[page-1].get_text('text', clip=rect).split())


def extract(doc, data, out, include_text):
    if len(doc) != 15 or 'arXiv:1706.03762v7' not in doc[0].get_text():
        raise ValueError('Expected the 15-page arXiv:1706.03762v7 PDF')
    items = []
    for item in data['items']:
        items.append(item)
        n = item.get('n')
        if item['type'] == 'fig':
            page, clip, caption = FIGURES[n]
            if region(doc, page, caption) != f"Figure {n}: {item['en']}":
                raise ValueError(f'Figure {n} caption mismatch on page {page}')
            pix = doc[page-1].get_pixmap(clip=clip, dpi=500, alpha=False, annots=False)
            pix.pil_save(str(out/item['image']), format='WEBP', lossless=True)
        if not include_text or item['type'] not in ('fig', 'h'):
            continue
        for sections, zh in PASSAGES.get(n, []):
            parts = [region(doc, page, (105, top, 508, bottom)) for page, top, bottom in sections]
            if not all(parts):
                raise ValueError(f'Empty source passage at {sections}')
            en = ' '.join(parts).replace('V .', 'V.')
            en = re.sub(r'\bd(model|k|v)\b', r'd<sub>\1</sub>', en)
            items.append([zh, en])
    if include_text:
        data['meta'][-1] = ['第 3–5 页 · 正文、原图与公式节选', 'pp. 3–5 · Selected passages, figures and equations']
    data['items'] = items
    (out/'paper.json').write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pdf', type=Path)
    parser.add_argument('output', type=Path, help='Use a separate working directory')
    parser.add_argument('--include-text', action='store_true', help='Align five paragraphs from your PDF')
    args = parser.parse_args()
    base = Path(__file__).resolve().parent
    if args.output.resolve() == base:
        parser.error('Choose a directory outside examples')
    args.output.mkdir(parents=True, exist_ok=True)
    template = json.loads((base/'paper.json').read_text(encoding='utf-8'))
    with fitz.open(args.pdf) as pdf:
        extract(pdf, template, args.output, args.include_text)
