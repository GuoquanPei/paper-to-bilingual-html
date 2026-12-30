# 英文论文转中英双语 HTML

把英文论文做成可离线阅读和批注的单个 HTML 文件。可以只看中文、切回英文，或逐段对照。选中一句话写下问题，放大一幅图圈出细节，再把全文和笔记一起另存。

**源码公开 · 仅限非商业使用**　[许可条款](LICENSE) · [技能说明](SKILL.md)

## 《Attention Is All You Need》中英全文对照

**[下载完整双语 HTML](https://github.com/GuoquanPei/paper-to-bilingual-html/raw/refs/heads/main/examples/reader.html)**　·　[查看双语输入](examples/paper.json)　·　[核对原版 PDF](https://arxiv.org/pdf/1706.03762v7)

下载后用 Chrome、Edge 或其他现代浏览器打开即可离线阅读。正文、译文、图表、公式和批注工具均内嵌在同一个文件中。GitHub 的源码预览页不会运行阅读器。

![双语模式下的论文标题、作者、目录及中英文摘要](examples/preview.png)

本示例按 Ashish Vaswani 等人的《Attention Is All You Need》（[NIPS 2017](https://papers.nips.cc/paper_files/paper/2017/hash/3f5ee243547dee91fbd053c1c4a845aa-Abstract.html)，[arXiv:1706.03762v7](https://arxiv.org/abs/1706.03762v7)）制作。中文为本项目的非官方译文，保留原文编号。读者可通过目录跳转，也可点击正文中的引文编号、图号和表号核对上下文。

| 原稿内容 | 在阅读器中查看 |
| --- | --- |
| 摘要、正文第 1–7 节、作者贡献、脚注及致谢 | 顶栏切换中文、英文或逐段对照。标题下可展开作者单位与通信信息。 |
| 图 1–5 | 保留原图、分图和图内英文。图注逐句对照，展开「图表内文字译文」可查阅标签和附录例句。 |
| 表 1–4 | 表内数据可复制。点击「查看原表」可核对 PDF 中的原始布局、合并单元格与加粗项。 |
| 公式 | 使用 MathML 排版式（1）到式（3），保留多头注意力和正弦、余弦位置编码的无编号公式。 |
| 参考文献与附录 | 完整保留 40 条英文著录，并附中文题名。文后收录原稿第 13–15 页的注意力可视化。 |

原文摘要和表 2 的英译法 BLEU 分数为 41.8，第 6.1 节正文为 41.0。中英文均照录各处数值。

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

[示例输入](examples/paper.json) 包含逐段对齐的中英文、原图、表格、公式和参考文献。各内容块的 `pages` 记录对应的 PDF 页码。每个双语数组依次放中文和英文。完整字段和校对流程见 [SKILL.md](SKILL.md)。纯文本组装只需标准库，内嵌图片使用 Pillow。

### 从原版 PDF 复核图表

上面的构建命令可以直接生成全文。若要重新提取原图和原表，请将 [arXiv 第 7 版](https://arxiv.org/pdf/1706.03762v7) 保存为 `work/1706.03762v7.pdf`，然后执行以下命令。

~~~bash
python examples/from_pdf.py work/1706.03762v7.pdf build/attention
python scripts/build.py build/attention/paper.json build/attention.html
~~~

[提取脚本](examples/from_pdf.py) 仅适用于这篇论文的第 7 版。它按记录的页面和坐标渲染 5 幅插图和 4 张原表，使用无损 WebP 编码，并将已校对的完整双语输入复制到输出目录。脚本不向外部服务发送 PDF。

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

《Attention Is All You Need》原文及相关第三方材料的权利归原权利人。原稿首页的图表转载说明已随文保留。项目许可不对这些材料另行授权。论文、译文和个人笔记等独立内容的权利归属不因使用本工具而改变。第三方依赖适用各自的许可。提交问题时，请只附可公开的最小示例。
