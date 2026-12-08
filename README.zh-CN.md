# Plasma 6 Gruvbox

[English](README.md) | [简体中文](README.zh-CN.md)

为 KDE Plasma 6 提供的完整 [Gruvbox](https://github.com/morhetz/gruvbox)
配色方案。

![Plasma 6](https://img.shields.io/badge/Plasma-6-3daee9)
![KDE Frameworks 6](https://img.shields.io/badge/KDE%20Frameworks-6-1d99f3)
![License: MIT](https://img.shields.io/badge/license-MIT-green)

![Gruvbox Dark 与 Light 预览](preview/gruvbox-preview.png)

## 项目简介

Plasma 6 使用的一些色组，在 Plasma 5 时代的 Gruvbox 移植中通常并不完整：
`Colors:Header`、`Colors:Complementary`，以及非活动状态的 Header 变体。
这些色组缺失时，KDE 会回退到 Breeze 默认色，导致标题栏层次消失、Tooltip
变成白色、锁屏变蓝灰，以及不同组件的 Header 颜色不一致。

本项目基于 Gruvbox 官方调色板提供 6 个完整的 `.colors` 文件，以及匹配的
Konsole 配色：

- 包含 Plasma 6 的全部 7 个色组，每组 12 个角色；
- 完整的 `[Colors:Header]` 与 `[Colors:Header][Inactive]`；
- 匹配的 `[Colors:Complementary]` 与 `[Colors:Tooltip]`；
- 与 Header 一致的 `[WM]` 标题栏颜色；
- Konsole Dark 与 Light 配色；
- Active 状态文字角色满足 WCAG AA 4.5:1；
- 所有文件由仓库内的脚本生成并校验。

## 配色变体

| 文件 | 风格 | View | Window | Header / Button |
|---|---|---|---|---|
| `GruvboxDarkSoft.colors` | Dark Soft | `#32302f` | `#3c3836` | `#504945` |
| `GruvboxDark.colors` | Dark Medium（推荐） | `#282828` | `#32302f` | `#3c3836` |
| `GruvboxDarkHard.colors` | Dark Hard | `#1d2021` | `#282828` | `#3c3836` |
| `GruvboxLightSoft.colors` | Light Soft | `#f2e5bc` | `#ebdbb2` | `#d5c4a1` |
| `GruvboxLight.colors` | Light Medium（推荐） | `#fbf1c7` | `#f2e5bc` | `#ebdbb2` |
| `GruvboxLightHard.colors` | Light Hard | `#f9f5d7` | `#fbf1c7` | `#ebdbb2` |

深色方案使用亮橙色 `#fe8019` 作为选择色，浅色方案使用焦橙色
`#af3a03`。当强调色模式设为 **“从配色方案”** 时，该颜色同时作为
Plasma 强调色。所有 Active 状态文字角色的最低对比度为 4.5:1。

匹配的 Konsole 配色位于 `konsole/GruvboxDark.colorscheme` 和
`konsole/GruvboxLight.colorscheme`。

## 安装

### 脚本安装

```bash
./install.sh
```

脚本会把配色文件复制到
`${XDG_DATA_HOME:-$HOME/.local/share}/color-schemes/`。

### 手动安装

```bash
mkdir -p ~/.local/share/color-schemes
cp color-schemes/*.colors ~/.local/share/color-schemes/
```

打开 **系统设置 → 颜色与主题 → 颜色**，选择对应的 Gruvbox 方案。

### 设置强调色

将 **强调色** 设为 **“从配色方案”**。

Plasma 6 会把自定义强调色单独保存在 `kdeglobals` 中。如果存在自定义强调色，
它会覆盖方案中的 `ForegroundActive`、`ForegroundLink`、`DecorationFocus`、
`DecorationHover`，并重新染色 Selection 背景。选择“从配色方案”后，
Gruvbox 的 Selection 颜色会直接作为强调色使用。

应用后建议注销并重新登录，让正在运行的 Qt/KDE 应用重新加载调色板。

### 命令行

```bash
plasma-apply-colorscheme GruvboxDark
```

该命令会应用配色，但不会重置已有的自定义强调色。应用后仍需在系统设置中
确认强调色选项。

### Konsole

`konsole/` 目录提供匹配的 ANSI 配色：

```bash
mkdir -p ~/.local/share/konsole
cp konsole/*.colorscheme ~/.local/share/konsole/
```

在 Konsole 中打开 **设置 → 编辑当前配置文件 → 外观**，选择
`Gruvbox Dark` 或 `Gruvbox Light`。

## 兼容性

| 组件 | 状态 |
|---|---|
| KDE Plasma 6.x | 支持 |
| KDE Frameworks 6 | 支持 |
| Konsole（KF6 版本） | 支持 |
| KDE Plasma 5 | 不支持 |
| Qt 5 应用 | 不在本项目支持范围内 |

本项目在 Plasma 6.8.4、KDE Frameworks 6.32 上开发和验证。

## 设计

配色使用三级背景层次，使内容区、窗口框架和标题栏保持清晰区分：

| 角色 | Dark | Light |
|---|---|---|
| View | `#282828` | `#fbf1c7` |
| Window | `#32302f` | `#f2e5bc` |
| Header / Button | `#3c3836` | `#ebdbb2` |
| Tooltip | `#504945` | `#ebdbb2` |
| Complementary | `#1d2021` | `#282828` |
| Selection | `#fe8019` / `#282828` | `#af3a03` / `#fbf1c7` |

浅色方案在 `[Colors:Complementary]` 中刻意使用深色 Gruvbox，以适配
锁屏、注销界面和部分全屏查看器。

完整的调色板映射与对比度说明见
[docs/design.md](docs/design.md)（英文）。

## Plasma 6 配色机制

Plasma 配色方案是 KConfig 格式的 `.colors` 文件。Plasma 6 会应用以下
7 个色组：

```
Colors:View           视图、列表、文本输入框
Colors:Window         窗口、菜单、面板
Colors:Button         按钮及按钮类控件
Colors:Selection      选中文本和选中项
Colors:Tooltip        Tooltip 和 What's This
Colors:Complementary  锁屏、注销、全屏查看器
Colors:Header         标题栏和应用内 header bar
```

每个色组包含 12 个角色。缺失的色组或角色不会从方案的其他部分继承，而是
回退到 Breeze 默认值；`Colors:Header` 是例外，其回退值来自
`Colors:Window`。

完整的格式说明、回退规则、强调色行为和常见问题见
[docs/plasma6-color-schemes.md](docs/plasma6-color-schemes.md)（英文）。

## 验证

```bash
python3 tools/check_scheme.py
python3 tools/generate.py --check
python3 tools/generate_konsole.py --check
```

`check_scheme.py` 会验证：

- 7 个色组和每组 12 个角色是否齐全；
- `[General] ColorScheme` 是否与文件名一致；
- `[Colors:Header][Inactive]` 是否存在；
- Active 状态的所有文字角色是否达到 4.5:1。

`generate_konsole.py --check` 会验证 Konsole 配色段落和前景对比度。

当前结果：

```
ok   GruvboxDark.colors
ok   GruvboxDarkHard.colors
ok   GruvboxDarkSoft.colors
ok   GruvboxLight.colors
ok   GruvboxLightHard.colors
ok   GruvboxLightSoft.colors

6 file(s) passed.
Konsole schemes passed.
```

开发过程中还会使用 KDE Frameworks 的 `KColorScheme` 直接加载生成文件，
确认 Header、Complementary 和 Tooltip 返回的是文件中的颜色，而不是
Breeze 默认值。

## 开发

依赖：

- Python 3.10 或更高版本；
- Pillow，仅用于重新生成预览图。

```bash
python3 -m pip install -r requirements.txt   # 可选，仅预览图需要
python3 tools/generate.py            # 重新生成 color-schemes/*.colors
python3 tools/generate.py --check    # 重新生成并检查 Plasma 对比度
python3 tools/generate_konsole.py    # 重新生成 konsole/*.colorscheme
python3 tools/generate_konsole.py --check
python3 tools/check_scheme.py        # 校验已提交的 Plasma 方案
python3 tools/render_preview.py      # 重新生成预览图
```

生成后的 `.colors` 文件会提交到仓库。修改配色时应编辑
`tools/generate.py`，而不是直接修改生成文件。

### 仓库结构

```
color-schemes/   生成的 Plasma .colors 文件
konsole/         生成的 Konsole .colorscheme 文件
docs/            格式参考与设计说明
preview/         生成的预览图
tools/           生成器、校验器和预览渲染器
```

## 范围

本仓库只包含 Plasma 与 Konsole 配色，不包含：

- Plasma 样式（desktop theme）或面板 SVG；
- 窗口装饰；
- 图标或光标主题；
- GTK 主题；
- SDDM 登录主题；
- Konsole 配置、字体或窗口设置。

`.colors` 文件控制 Qt/KDE 应用的调色板。Plasma 面板和 plasmoid 可能使用
当前 Plasma 样式自带的 `colors` 文件。Breeze 样式自带 `colors`，因此仅安装
Gruvbox 配色不会自动改变 Breeze 面板背景；完整桌面效果需要搭配适配
Plasma 6 的 Gruvbox Plasma 样式。

窗口装饰、GTK 应用、SDDM 和 Flatpak 应用都有各自的主题机制，不在本项目
范围内。Konsole 配色已包含在本项目中，但配置文件、字体和窗口设置仍由
Konsole 管理。

## 相关项目

Gruvbox 已有多个 KDE 移植和集成项目。本项目专注于 Plasma 6 色组完整性、
可预测的回退行为和可量化的对比度，可与完整的全局主题或 Plasma 样式配合使用。

- [morhetz/gruvbox](https://github.com/morhetz/gruvbox) — 原始调色板
- [SylEleuth/gruvbox-plus-kde](https://github.com/SylEleuth/gruvbox-plus-kde)
- [DoomArtia/Gruv-Plasma](https://github.com/DoomArtia/Gruv-Plasma)
- [KDE Store: Gruvbox plasma colors](https://store.kde.org/p/1327717)

## 参与贡献

欢迎提交改进。开发环境、对比度要求和 Pull Request 规范见
[CONTRIBUTING.md](CONTRIBUTING.md)（英文）。

## 许可

配色值来自 MIT 许可的
[morhetz/gruvbox](https://github.com/morhetz/gruvbox) 调色板。生成脚本、
文档及其他项目文件使用 MIT 许可，详见 [LICENSE](LICENSE)。
