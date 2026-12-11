# 2026 届研究生论文规范适配（开发中）

本分支是学生平台对 stone-zeng/fduthesis 的独立维护工作，非研究生院官方发行。
基线：上游 `af18bb38a6d937e9734e9b9cf19daccd45ba4061`（2024-05-06）。
保留 LPPL-1.3c 与原作者署名；不把派生的 .cls 作为源文件维护。

## 依据
- [研究生院 2026.06 修订版](https://gs.fudan.edu.cn/6b/9f/c2806a27551/page.htm)（2026-06-15，含正式 Word 样本及 GB/T 7714-2025 链接）。
- [图书馆论文提交要求](https://library.fudan.edu.cn/e7/ae/c42789a518062/page.htm)。
- 数学科学学院[2025 研究生写作讲座](https://math.fudan.edu.cn/8f/bc/c30383a757692/page.htm)与[2026 讲座](https://math.fudan.edu.cn/36/38/c30286a800312/page.htm)。另在[研究生教育 → 下载专区 → 学位](https://math.fudan.edu.cn/30396/list.htm) 找到学院正式发布的 2026-07-08 测试包。
- 本科另据[数院 2026 毕业论文模板](https://math.fudan.edu.cn/2b/0d/c30360a666381/page.htm)；其 ZIP 内为杨闻浩 2024-03 的 ctexrep 模板，不与博士硕士规范混用，不在本分支改本科版。

## 数院研究生 TeX 测试版（2026-07-08）

- [原始 RAR 下载](https://math.fudan.edu.cn/_upload/article/files/7d/ea/379bbd284236a1bfaf806f7ff1a8/51d97fff-dcda-4901-8af2-aca0d3bb2df2.rar)，SHA-256 `a67f36d641f29dab550d9efab477de9f7ae3a3934075bf1e05504deef0d501b4`。
- 压缩包内含两个重复的源码目录，三个 .dtx 的文件哈希完全一致。与上游 2024-05-06 提交相比，主要差异是缺少 2024 年的全局/局部变量赋值修复；因此不应以该旧源码覆盖新上游。
- 附带的更新说明明确将 2026 改动集中在 docs/setup.tex（198 行），包括封面分类号、摘要、目录颜色、英文字体、参考文献。其封面定义写死学校代码和编译日，并覆盖原有密级逻辑。应保留上游相关配置能力。
- 现有 2023 年 TeX-kit 补丁主要是本科 2019 版封面和按年份切换模板的编辑接口，不能当作研究生 2026 版。
- 优先逐项确认已有适配，再将符合规范且独立可复用的改动迁入 fork；不直接复制个人论文内容或学位信息。

## 第一轮差异核验

|范围|上游当前状态|2026 适配任务|
|---|---|---|
|封一|学号在右上；信息栏依次院系、专业、姓名、指导教师、完成日期；CLC 已有字段但不在封面右上组|按附件一重排六行；左上分类号、右上学校代码及密级；可选同等学力人员/英文项目；导师姓名与职称、正式培养单位|
|学位类别|已有 academic/professional，doctor/master 分开|复用，而非另设重复枚举|
|正文|中文类已有小四、20pt 设计|实际测量与校验中英文类、字体、A4 边距与章节分页|
|前置部分|已有指导小组、摘要、目录及图表目录机制|核查顺序、摘要标题、关键词、独立页面，确保图表存在时有清单|
|声明|已有两份声明与签名字段，文字与新文件一致|对照附件二版式与电子版末页签署要求|
|参考文献|上游默认 BibLaTeX 分支指定 GB/T 7714-2015；BibTeX numerical 映射 gbt7714-numeric，实际标准取决于安装版本|数院测试包选择 gb7714-2025；TeX Live 2026 gbt7714 3.1.1 的 gbt7714-numeric.bst 已明确生成于 2025,numeric 选项，两种后端都应根据实际样式版本及输出验证|
|打印|可选双面|核验正文右页起及封面、书脊、装订说明|

这是一张验收清单，不表示以上项目已经全部实现或通过院系审核。

## GB/T 7714-2025 实现验证（开发分支）

`bib-backend` 仍支持 `bibtex` 和 `biblatex`；`bib-style=numerical/author-year` 分别映射至明确版本：

- BibTeX：`gbt7714-2025-numeric.bst` / `gbt7714-2025-authoryear.bst`，需安装提供 2025 样式的 gbt7714。
- BibLaTeX：`gb7714-2025` / `gb7714-2025ay`，需要相应样式和兼容 Biber。

测试夹具 `test/bibliography-2025.tex` 与 `test/bibliography-2025.bib` 使用虚构论文及书籍，测试中英文条目、连续引用、行内引用及页码引用。先运行 `l3build unpack`，在临时目录使用生成的类和夹具。以包装入口选择组合，例如 `\def\BibliographyBackend{biblatex}\def\BibliographyStyle{numerical}\input{bibliography-2025.tex}`，按 XeLaTeX → BibTeX 或 Biber → XeLaTeX × 2 编译。

macOS TeX Live 2026：BibTeX 两种样式和 BibLaTeX 顺序编码制已完成实际编译，无未定义引用；BibLaTeX 著者—出版年制虽已识别正确样式，但 Biber 2.22 的 macOS 二进制缺失中文拼音排序数据（[上游 issue #514](https://github.com/plk/biber/issues/514)，开发版已修复，正式 2.23 待发布核验）。保持中文排序，不以变更 locale 掩盖此问题。Windows、Linux 和 LuaLaTeX 校验尚待执行。
