# 字体发现约定

`scripts/check_fonts.py` 通过 `templates/common/python/font_files.py` 读取
`templates/common/typography/font-policy-2026.json` 的 `font_files` 候选名，在以下位置查找：

1. `--font-dir` 指定的目录
2. 上次成功保存的 `thesis/sztu-fonts.local.json` 里的 `font_dir`
3. `SZTU_FONT_DIR`（多个目录用系统路径分隔符）
4. 项目根目录的 `fonts.local/`
5. Windows：`%WINDIR%\Fonts`、`%LOCALAPPDATA%\Microsoft\Windows\Fonts`
6. macOS / Linux 的系统字体目录

找到后会用 XeLaTeX 逐个试加载，全部通过才写 `sztu-fonts.local.tex`。任何缺失都会让编译停止，**不会自动替换字体**。7 套过程文档通过 `font_files.py` 使用同一套候选名，因此任务书的华文行楷和中期检查的方正小标宋简体也走这里；`check_env.py` 会逐套调用 `latex/render.py --check-fonts`。

## 为什么候选名里同时有 `STZhongsong.ttf` 和 `STZHONGS.TTF`

- 上游仓库把字体文件命名为 `STZhongsong.ttf`；
- Windows 安装华文中宋后，系统文件名通常是 `STZHONGS.TTF`（少一个 `ong`，不是单纯大小写差异）。

如果只列 `STZhongsong.ttf`，在标准 Windows 安装上会误报“缺少华文中宋”。本工作区在
`font-policy-2026.json` 的 `STZhongsong.candidates` 里补了 `STZHONGS.TTF`；同理补了
`STXINGKA.TTF` 作为华文行楷的候选。

修改候选名时只改 JSON，不要改发现逻辑；新增候选必须是同一字体的合法文件名别名。

