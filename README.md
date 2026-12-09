<div align="center">

<img src="icon.png" alt="vscode-grok-dark" width="96" height="96">

# vscode-grok-dark

**2026 Dark 的界面，Grok Build Dark 的代码配色。**


</div>

[![vscode-grok-dark 完整界面预览（点击看原图）](images/preview-marketplace.png)](https://github.com/user-attachments/assets/e6bfbd0b-6a44-45a7-a48e-6dc314ed13c6)

[点击查看完整分辨率截图](https://github.com/user-attachments/assets/e6bfbd0b-6a44-45a7-a48e-6dc314ed13c6)

`vscode-grok-dark` ：**界面保持 VS Code 自带的 2026 Dark，只把代码窗口里的字体颜色换成 Grok Build Dark 的配色。**

## 特性

- **只改代码窗口**：侧边栏、活动栏、标签页、面板、状态栏、终端全部保持 2026 Dark 的颜色。
- **完整的语法配色**：115 条 TextMate 规则 + 35 条语义高亮规则，C/C++、TypeScript、Python、Go、JSON、CSS、Markdown 都能正确着色。
- **括号配对着色**：六种深浅的蓝粉色，嵌套再深也不迷路。
- **斜体参数与注释**：函数参数、注释使用斜体，一眼就能和变量区分开。

### 包含的 4 套主题 / Included themes

| 主题 / Theme | 说明 / Description |
| --- | --- |
| `vscode-grok-dark` | 2026 Dark 界面 + Grok Build Dark 代码配色 |
| `vscode-grok-dark-classic` | 2026 Dark 界面 + Grok Build Dark Classic 代码配色 |
| `cursor-dark-color-theme` | 原版 Cursor Dark 主题（完整界面 + 代码配色） |
| `cursor-dark-classic-color-theme` | 原版 Cursor Dark Classic 主题（完整界面 + 代码配色） |

后两套是原始主题文件，不基于 2026 Dark 修改。

### Starship 终端风格

所有主题都内置了与截图一致的终端 ANSI 调色板：

- 青色 `#29B8DB`、洋红 `#D670D6`、绿色 `#23D18B`、黄色 `#F5F543`
- 背景：混合主题为 `#191A1B`，原版 Cursor 主题为 `#141414`
- 字体默认使用 `JetBrainsMono Nerd Font`，字号 16

提示符由 Starship 生成。扩展附带了一份 [starship.toml](starship.toml)，可复制到 `%USERPROFILE%\.config\starship.toml`，或把 shell 配置里的 `STARSHIP_CONFIG` 指向该文件。配置使用 `❯`、`●`、`` 等 Nerd Font 字形，需要安装 JetBrainsMono Nerd Font。

## 安装

1. 打开扩展面板（`Ctrl+Shift+X`）。
2. 搜索 `vscode-grok-dark`。
3. 点击 **安装**，然后选择主题：`Ctrl+K Ctrl+T` → `vscode-grok-dark`。

也可以用命令行安装：

```bash
code --install-extension shiyd.vscode-grok-dark
```

- 工作台配色来自 VS Code 内置的 **2026 Dark** 主题（Microsoft，MIT License）。
- 代码窗口的语法配色来自 **Grok Build Dark** 主题。

本主题与 Microsoft、Anysphere（Cursor）及 xAI 没有关联。产品名称仅用于说明配色来源。

## 发布说明 / Release workflow

本仓库配置了自动发版工作流：推送到 `main` 分支后，机器人会自动把 `package.json` 的版本号加一并发布到 VS Marketplace 和 Open VSX。详见 `.github/workflows/publish.yml`。

### 正常发版

修改代码或文档后，正常提交并推送即可：

```bash
git add -A
git commit -m "update theme"
git push origin main
```

机器人会自动完成：

1. 把 `package.json` 版本号的 patch 位加一，例如 `1.0.4` → `1.0.5`；
2. 以 `github-actions[bot]` 身份提交版本号改动，打上 `v1.0.5` 标签并推送；
3. 发布到 VS Marketplace 和 Open VSX。

不需要手动改版本号，也不需要手动打标签。

### 只改文档、不想发版

在**最新一次提交**的信息里带上 `[skip release]`：

```bash
git add README.md
git commit -m "docs: 修正文档错别字 [skip release]"
git push origin main
```

工作流仍会运行，但会跳过升版本号、打标签和发布。

注意工作流只检查最新一次提交（git log -1），所以标记必须放在最上面的那条提交里：

```bash
# 正确：最新提交带标记
git commit -m "docs: 更新说明 [skip release]"

# 错误：标记在旧提交里，最新提交没带，照样会发版
git commit -m "docs: 更新说明"
git commit -m "docs: 再改一句"
```

如果提交还没推送，可以 amend：

```bash
git commit --amend -m "docs: 更新说明 [skip release]"
git push origin main
```

如果已经推送，就再加一条空提交：

```bash
git commit --allow-empty -m "chore: 不发版 [skip release]"
git push origin main
```

`[skip release]` 的格式必须原样书写，大小写和空格都不能改。

### 查看发布状态

- GitHub Actions：https://github.com/ihsgnodoay/vscode-grok-dark/actions
- VS Marketplace：https://marketplace.visualstudio.com/items?itemName=shiyd.vscode-grok-dark
- Open VSX：https://open-vsx.org/extension/shiyd/vscode-grok-dark

## License

[MIT](LICENSE)
