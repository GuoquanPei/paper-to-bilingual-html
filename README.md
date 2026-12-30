# 英文论文转中英双语 HTML

把英文论文做成可离线阅读和批注的单个 HTML 文件。可以只看中文、切回英文，或逐段对照。选中一句话写下问题，放大一幅图圈出细节，再把全文和笔记一起另存。

**源码公开 · 仅限非商业使用**　[许可条款](LICENSE) · [技能说明](SKILL.md)

## 试读《Attention Is All You Need》

**[下载双语示例 HTML](https://github.com/GuoquanPei/paper-to-bilingual-html/raw/refs/heads/main/examples/reader.html)**　·　[查看示例输入](examples/paper.json)　·　[阅读原论文](https://arxiv.org/abs/1706.03762v7)

下载后用 Chrome、Edge 等浏览器打开，无需安装 Python，也可离线阅读。GitHub 的源码预览页不会运行阅读器。

![《Attention Is All You Need》摘要中英对照。左栏高亮中文译文，右栏选中英文原句并显示批注工具。](examples/preview.png)

这份**节选导读**从 Transformer 的摘要原句和中文译文开始。读到缩放点积注意力时，可以放大图 1，圈出缩放前后变化最大的权重。再到表 1 对比不同注意力头数的 BLEU 分数，给实验结论写一条批注。

原作由 Ashish Vaswani 等人发表于 [NeurIPS 2017](https://papers.nips.cc/paper_files/paper/2017/hash/3f5ee243547dee91fbd053c1c4a845aa-Abstract.html)。示例依据 [arXiv 第 7 版](https://arxiv.org/pdf/1706.03762v7) 编写，引用摘要中的一个句子，讲解原文式（1），并选取原文表 3 的基础模型和 A 组实验数据。其余双语讲解、数值算例与配图由本项目编写和绘制。下载的示例不含预置批注。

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

> 使用 $paper-to-bilingual-html 把这篇英文论文全文翻译成简体中文，保留图表、公式和参考文献，生成支持中英文切换、逐段对照、批注和勾画的离线 HTML。

扫描件、双栏排版和复杂公式需要核对。处理保密稿件前请确认所用助手与工作环境符合稿件的保密要求。输出网页可离线阅读，制作过程中的数据处理取决于所选助手和环境。

## 本地运行脚本

建议使用 Python 3.10 或更高版本。在仓库根目录执行。下例中的 `python` 指向当前 Python 3 环境。

~~~bash
python -m pip install -r requirements.txt
python scripts/build.py examples/paper.json build/demo.html
~~~

[示例输入](examples/paper.json) 包含中英段落、表格、图像和 MathML 公式。每个双语数组依次放中文和英文。完整字段和校对流程见 [SKILL.md](SKILL.md)。纯文本组装只需标准库，内嵌图片使用 Pillow。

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
