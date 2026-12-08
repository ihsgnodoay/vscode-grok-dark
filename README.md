<div align="center">
<img width="2560" height="1380" alt="image" src="https://github.com/user-attachments/assets/33b2b9ae-e045-4441-a2a0-a2429288f6d8" />

<img src="icon.png" alt="vscode-grok-dark" width="96" height="96">

# vscode-grok-dark

**2026 Dark 的界面，Grok Build Dark 的代码配色。**

The workbench of VS Code **2026 Dark** with the editor syntax colors of **Grok Build Dark**.

</div>

![C 代码预览 / C preview](images/preview-c.png)

## 这是什么 / What is it

很多暗色主题一装上，整个编辑器就“换了个 App”：侧边栏、标签页、终端、状态栏全都跟着变。

`vscode-grok-dark` 反其道而行：**界面保持 VS Code 自带的 2026 Dark，只把代码窗口里的字体颜色换成 Grok Build Dark 的配色。**

结果就是你熟悉的工作台，加上一套更柔和、层次更清楚的语法高亮。

Most dark themes repaint the entire workbench. `vscode-grok-dark` keeps the VS Code **2026 Dark** workbench and swaps in the **Grok Build Dark** syntax palette inside the editor only.

![TypeScript 代码预览 / TypeScript preview](images/preview-ts.png)

## 特性 / Features

- **只改代码窗口**：侧边栏、活动栏、标签页、面板、状态栏、终端全部保持 2026 Dark 的颜色。
- **完整的语法配色**：115 条 TextMate 规则 + 35 条语义高亮规则，C/C++、TypeScript、Python、Go、JSON、CSS、Markdown 都能正确着色。
- **括号配对着色**：六种深浅的蓝粉色，嵌套再深也不迷路。
- **斜体参数与注释**：函数参数、注释使用斜体，一眼就能和变量区分开。

- Editor-only change: workbench, activity bar, tabs, panel, status bar and terminal stay 2026 Dark.
- Full syntax palette: 115 TextMate rules and 35 semantic highlighting rules.
- Bracket pair colorization with six shades of blue and pink.
- Italic parameters and comments.

## 安装 / Install

1. 打开扩展面板（`Ctrl+Shift+X`）。
2. 搜索 `vscode-grok-dark`。
3. 点击 **安装**，然后选择主题：`Ctrl+K Ctrl+T` → `vscode-grok-dark`。

也可以用命令行安装：

```bash
code --install-extension shiyd.vscode-grok-dark
```

## 配色 / Palette

| 元素 / Token | 颜色 / Color | 示例 / Sample |
| --- | --- | --- |
| 关键字 Keyword | `#FF9690` | `switch` `return` `const` |
| 函数 / 宏 Function / Macro | `#FF8750` | `main()` `sprintf()` |
| 类型 / 类 Type / Class | `#ACCFFF` | `uint8_t` `Theme` |
| 字符串 String | `#AD90FF` | `"hello"` |
| 数字 Number | `#FFACCB` | `1000.0f` |
| 注释 Comment | `#F5F5F599` 斜体 | `/* ... */` |
| 参数 Parameter | `#F5F5F5` 斜体 | `subCmd` |
| 默认文字 Text | `#F5F5F5` | `pRes->value` |
| 编辑器背景 Editor background | `#121314` | 2026 Dark |

## 致谢 / Credits

- 工作台配色来自 VS Code 内置的 **2026 Dark** 主题（Microsoft，MIT License）。
- 代码窗口的语法配色来自 **Grok Build Dark** 主题。

本主题与 Microsoft、Anysphere（Cursor）及 xAI 没有关联。产品名称仅用于说明配色来源。

This theme is not affiliated with Microsoft, Anysphere (Cursor) or xAI. Product names are used only to describe the color sources.

## License

[MIT](LICENSE)
