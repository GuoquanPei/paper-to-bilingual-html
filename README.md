# 英文论文转中英双语 HTML

把英文论文做成可离线阅读和批注的单个 HTML 文件。可以只看中文、切回英文，或逐段对照。选中一句话写下问题，放大一幅图圈出细节，再把全文和笔记一起另存。

**源码公开 · 仅限非商业使用**　[许可条款](LICENSE) · [技能说明](SKILL.md)

## 试读《Attention Is All You Need》

**[下载双语示例 HTML](https://github.com/GuoquanPei/paper-to-bilingual-html/raw/refs/heads/main/examples/reader.html)**　·　[查看示例输入](examples/paper.json)　·　[阅读原论文](https://arxiv.org/abs/1706.03762v7)

下载后用 Chrome、Edge 等浏览器打开，无需安装 Python，也可离线阅读。GitHub 的源码预览页不会运行阅读器。

![原论文图 2 的左右分图和中英图注，左侧为缩放点积注意力，右侧为多头注意力。](examples/preview.png)

这份**原图与公式节选**取自 Ashish Vaswani 等人的《Attention Is All You Need》（[NeurIPS 2017](https://papers.nips.cc/paper_files/paper/2017/hash/3f5ee243547dee91fbd053c1c4a845aa-Abstract.html)，[arXiv 第 7 版](https://arxiv.org/pdf/1706.03762v7)）。点击图片可放大、勾画。展开「图表内文字译文」可逐项对照图中的英文标签。

| 原稿位置 | 阅读器内容 |
| --- | --- |
| [第 3 页](https://arxiv.org/pdf/1706.03762v7#page=3) | [图 1](examples/figure-1.webp)　Transformer 模型架构 |
| [第 4 页](https://arxiv.org/pdf/1706.03762v7#page=4) | [图 2](examples/figure-2.webp)　缩放点积注意力和多头注意力，及式（1） |
| [第 5 页](https://arxiv.org/pdf/1706.03762v7#page=5) | 多头注意力及各注意力头的定义，沿用原文的无编号排版 |

两幅图均按 PDF 原版面完整提取，保留英文标注、箭头、颜色和原编号。图注按原句翻译。原论文首页列明图表转载条件，本学术节选注明原作者与出处。下载版不含预置笔记。若要对照阅读相关正文，可[从本地原稿生成含正文的版本](#从原版-pdf-生成正文节选)。

## 如何使用阅读器

| 想做的事 | 操作 |
| --- | --- |
| 对照原文 | 顶栏切换「中文」「English」「中英对照」。窄屏下两种语言按段落上下排列。 |
| 高亮或批注 | 选中文字，挑选颜色，再点「高亮」「下划线」「波浪线」或「写批注」。 |
| 在图上圈出细节 | 点击图片放大，点「勾画」，选择画笔、圈选、方框或箭头。完成后点击笔迹可添加文字。 |
| 回看疑问 | 在「批注」中搜索摘录或笔记，点击「定位」返回原文。也可以编辑、删除、撤销或重做。 |
| 换设备阅读 | 选择「批注」→「另存带批注的 HTML」。打开新副本即可继续。单独的「导出笔记」只生成文字摘录和笔记。 |

浏览器允许时，批注自动保存在当前浏览器的本地存储中。原文件不会被改写。清理缓存、使用隐私窗口或换设备前请另存副本。分享副本前检查其中是否有私人笔记。手绘笔迹随所在区域缩放，字号或栏宽改变后，段落会重新换行。精确标记句子时建议用选文高亮或划线。

## 在 Codex 中使用

本项目是一个 Agent Skill。翻译与校对由运行技能的 AI 助手完成。Python 脚本负责提取论文、组装已对齐的中英文和检查成品。阅读器没有内置翻译模型，不会在切换语言时请求在线翻译。

将整个仓库克隆到个人技能目录。以下命令适用于 macOS、Linux 和 Git Bash。

~~~bash
git clone https://github.com/GuoquanPei/paper-to-bilingual-html.git "$HOME/.agents/skills/paper-to-bilingual-html"
~~~

也可以把解压后的完整目录命名为 `paper-to-bilingual-html`，放在当前项目的 `.agents/skills/` 下。确保 `SKILL.md` 直接位于技能目录中。参阅 [Codex 技能目录说明](https://learn.chatgpt.com/docs/build-skills)。

提供有权处理的英文论文，在对话中输入下面的请求。

> 使用 $paper-to-bilingual-html 把这篇英文论文全文翻译成简体中文，使用原图，逐段核对译文，保留图表编号、公式和参考文献，生成支持中英文切换、逐段对照、批注和勾画的离线 HTML。

扫描件、双栏排版和复杂公式需要核对。处理保密稿件前请确认所用助手与工作环境符合稿件的保密要求。输出网页可离线阅读，制作过程中的数据处理取决于所选助手和环境。

## 本地运行脚本

建议使用 Python 3.10 或更高版本。在仓库根目录执行。下例中的 `python` 指向当前 Python 3 环境。

~~~bash
python -m pip install -r requirements.txt
python scripts/build.py examples/paper.json build/demo.html
~~~

[示例输入](examples/paper.json) 包含原图、中英图注、图内标签译文和 MathML 公式。每个双语数组依次放中文和英文。完整字段和校对流程见 [SKILL.md](SKILL.md)。纯文本组装只需标准库，内嵌图片使用 Pillow。

### 从原版 PDF 生成正文节选

将 [arXiv:1706.03762v7](https://arxiv.org/pdf/1706.03762v7) 保存为 `work/1706.03762v7.pdf`。下列命令在本地提取原图和 5 段英文正文，按段落配对中文译文，包括图 1 下方的段落、第 3.2.1 节前两段和第 3.2.2 节前两段。脚本合并第 4 至 5 页的跨页段落，保留公式下标。仅适用于上述版次。

~~~bash
python examples/from_pdf.py work/1706.03762v7.pdf build/attention --include-text
python scripts/build.py build/attention/paper.json build/attention.html
~~~

省略 `--include-text` 可重建上方的图文示例。[提取脚本](examples/from_pdf.py) 记录了原页和裁切坐标，使用 500 dpi 渲染原图，采用无损 WebP 编码，并逐字核对两条英文图注。输出目录应与示例目录分开。

### 从 PDF 提取材料

~~~bash
python scripts/scan.py work/input.pdf work/article
~~~

PyMuPDF 在输出目录生成每页预览、`ledger.txt` 和 `source.json`。可选参数 `--ocr` 需要另行安装 Tesseract 及英文语言包。检查阅读顺序和图表，完成翻译后把内容按示例整理成 `work/article/paper.json`，再运行以下命令。

~~~bash
python scripts/build.py work/article/paper.json build/article.html
~~~

### 升级以前生成的阅读器

仅适用于本项目生成、来源可信且尚未带批注功能的旧版文件。请保留原件。

~~~bash
python scripts/annotate.py work/old.html build/annotatable.html
~~~

### 验证成品

~~~bash
python -m playwright install chromium
python scripts/verify.py build/demo.html --screens build/check
~~~

也可用 `--browser` 指定已有 Chromium 的可执行文件。检查项包括桌面与手机布局、语言切换、图片、锚点、选文批注、撤销与重做、图上勾画、另存及重新打开。请另外核对译文和数值。只对自己刚生成的可信文件运行此检查。

## 授权

本项目采用[非商业使用许可 1.0](LICENSE)。允许依许可进行非商业学习、研究、修改和分享。未经权利人事先另行书面授权，禁止销售、提供收费服务、商业集成和其他商业使用。发布修改版时请保留许可、版权声明并说明改动。发布生成的 HTML 时请保留内嵌阅读器的许可注释。

《Attention Is All You Need》原文及相关第三方材料的权利归原权利人。项目许可不对这些材料另行授权。论文、译文和个人笔记等独立内容的权利归属不因使用本工具而改变。第三方依赖适用各自的许可。提交问题时，请只附可公开的最小示例。
