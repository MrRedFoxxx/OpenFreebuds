<div align="center">
<img src="docs/logo.png" width="192px" alt="" />
<h1>OpenFreebuds <small>（分支）</small></h1>
<p>用于管理 HUAWEI/Honor 无线耳机的桌面应用<br/>
带有更丰富的连接弹窗并支持新机型</p>
<p>
<img src="https://img.shields.io/github/v/release/MrRedFoxxx/OpenFreebuds" alt="分支发布版本"/>
<img src="https://img.shields.io/badge/license-GPL--3.0-blue" alt="许可证"/>
<a href="https://github.com/MrRedFoxxx/OpenFreebuds/actions/workflows/on_push.yml">
<img src="https://github.com/MrRedFoxxx/OpenFreebuds/actions/workflows/on_push.yml/badge.svg" alt="构建状态"/>
</a>
</p>
<p>
<a href="https://github.com/MrRedFoxxx/OpenFreebuds/releases"><b>💿 下载</b></a>
| <a href="https://github.com/melianmiko/OpenFreebuds"><b>原始项目</b></a>
</p>
<p>
<a href="./README.ru.md">🇷🇺 Русский</a> | <a href="./README.md">🇬🇧 English</a> | <b>🇨🇳 中文</b>
</p>
</div>

## 这是什么

这是 [MelianMiko](https://mmk.pw/en/) 的优秀应用
[OpenFreebuds](https://github.com/melianmiko/OpenFreebuds) 的**个人分支**。

- **基础版本：** 上游发行版 **0.18.1**（该标签对应的源码）；
- **原作者：** MelianMiko —— 主程序、蓝牙协议实现、驱动程序和界面的
  全部功劳都属于他；
- **许可证：** GPL-3.0，与上游相同；
- **状态：** 个人/实验性分支。这不是 OpenFreebuds 的官方发行版，
  上游不为其提供支持，分支中的问题由我负责。

本分支保留上游的全部功能，并增加了下面描述的内容，主要集中在连接弹窗
和 FreeBuds Pro 5 上。

## 本分支新增内容

### 1. 带有真实 HUAWEI 动画的连接弹窗

耳机连接时，应用可以显示一个弹窗，其中是来自 HUAWEI 资源的真实设备渲染图 ——
带动画，并且与你耳机的配色一致。

- **39 段动画**，覆盖 10 个型号 / 所有配色（FreeBuds Pro 5 / 4 / 3 / 2 / Pro、
  FreeBuds 6i / 3、FreeBuds Studio、FreeLace Pro 2、FreeClip 2），以及
  **67 张静态渲染图**，用于 HUAWEI 资源中没有视频的型号。
- **三种显示样式**（设置 → 界面 → *连接弹窗*）：
  - **OpenFreebuds style** —— 原始弹窗，只显示电量，没有图片；
  - **HUAWEI style** —— 类似 HUAWEI Audio 手机应用的大卡片：
    设备渲染图以及每个对象下方的电量指示器；
  - **Dynamic Island** —— 屏幕顶部边缘的黑色“药丸”；
- 弹窗位置：屏幕**底部**或**顶部**；
- 配色会根据 device-info TLV 自动识别；
- 所有动画都是 30 fps 的 WebP，通过 `QMovie` 播放；

> **动画不随本仓库分发** —— 这是受版权保护的 HUAWEI 媒体。
> 请从 HUAWEI 公共 CDN 在本地生成：
> `python scripts/fetch_popup_clips.py --all`（见下文）。没有它们应用也能运行 ——
> 卡片只是不会显示设备渲染图。

### 2. FreeBuds Pro 5 的额外功能

- **捏合手势：** 捏一下 / 两下 / 三下，通话中的不同变体，
  以及左右耳机各自独立的长按操作；
- **三击**；
- **“AI 键”长按操作：** 循环切换降噪、语音助手、
  快速音频（`0x2B 0x92 / 0x93` 和 `0x2B 0x16`，已在真实设备上验证）；
- **修正后的均衡器预设：** Bass、Balanced、Voice、Classical
  （此前部分 id 映射有误）；
- 协议细节 —— 见
  [docs/devices/HUAWEI_FreeBuds_Pro_5.md](./docs/devices/HUAWEI_FreeBuds_Pro_5.md)。


### 3. Windows 与驱动修复

- 移除了 FreeBuds Pro 驱动中重复的 `StateInEar` 处理程序；

### 4. 用于重新生成素材的工具

弹窗画面不是手工绘制的 —— 一切都可以从 HUAWEI 公共 CDN 重新生成：

| 脚本 | 用途 |
| --- | --- |
| `scripts/fetch_popup_clips.py` | 下载所有配色的资源包，确定内容边界，转换为 WebP |
| `scripts/video_to_webp.py` | 裁剪、抠掉背景，并把单个 MP4 转换为动态 WebP |
| `scripts/lottie_to_webp.py` | 把 Lottie JSON 渲染为动态 WebP |

```bash
# 所有型号、所有配色（需要 ffmpeg、Pillow、numpy）
python scripts/fetch_popup_clips.py --all --jobs 8
```

## 继承自上游的功能

- 动态托盘图标：当前降噪模式和电量；
- 托盘菜单，包含电量和降噪设置；
- 左耳、右耳和充电盒各自独立的数字图标；
- 设备设置对话框：均衡器、手势、自动暂停、双连接、
  低延迟模式、语音提示语言、音质；
- 内置 HTTP 服务器，用于远程控制和脚本；
- 全局热键（Windows 和 Xorg-Linux）。

![设置预览](docs/preview_1.png)

## 设备兼容性

与上游 0.18.1 相同。具体功能列表见各设备页面；
如果你的型号不在列表中，可以尝试相近型号的配置文件。

- [HUAWEI FreeBuds 3](./docs/devices/HUAWEI_FreeBuds_3.md)
- [HUAWEI FreeBuds 4i](./docs/devices/HUAWEI_FreeBuds_4i.md)
  - **HONOR Earbuds 2 / 2 SE / 2 Lite** —— 相同
- [HUAWEI FreeBuds 5i](./docs/devices/HUAWEI_FreeBuds_5i.md)
- [HUAWEI FreeBuds 6i](./docs/devices/HUAWEI_FreeBuds_6i.md)
- [HUAWEI FreeBuds Pro](./docs/devices/HUAWEI_FreeBuds_Pro.md)
- [HUAWEI FreeBuds Pro 2](./docs/devices/HUAWEI_FreeBuds_Pro_2.md)
- [HUAWEI FreeBuds Pro 3](./docs/devices/HUAWEI_FreeBuds_Pro_3.md)
  - **HUAWEI FreeBuds Pro 4** —— 相同
- [HUAWEI FreeBuds Pro 5](./docs/devices/HUAWEI_FreeBuds_Pro_5.md)
- [HUAWEI FreeBuds SE](./docs/devices/HUAWEI_FreeBuds_SE.md)
- [HUAWEI FreeBuds SE 2](./docs/devices/HUAWEI_FreeBuds_SE_2.md)
- [HUAWEI FreeBuds SE 4 ANC](./docs/devices/HUAWEI_FreeBuds_SE_4.md)
- [HUAWEI FreeBuds Studio](./docs/devices/HUAWEI_FreeBuds_Studio.md)
- [HUAWEI FreeClip](./docs/devices/HUAWEI_FreeClip.md)
- [HUAWEI FreeClip 2](./docs/devices/HUAWEI_FreeClip_2.md)
- [HUAWEI FreeLace Pro](./docs/devices/HUAWEI_FreeLace_Pro.md)
- [HUAWEI FreeLace Pro 2](./docs/devices/HUAWEI_FreeLace_Pro_2.md)

## 下载与安装

在本分支中构建，可在发布页面获取：

| 文件 | 说明 |
| --- | --- |
| `openfreebuds_<版本>_x86_64_windows.exe` | Windows x86_64 安装程序（需要管理员权限） |
| `openfreebuds_<版本>_x86_64_windows_portable.exe` | Windows x86_64 便携版，无需安装 |
| `openfreebuds-<版本>-py3-none-any.whl` | 用于 `pip install` 的 wheel，适用于任何操作系统 |
| `openfreebuds-<版本>.tar.gz` | 源码压缩包 |

仓库源码**不包含 HUAWEI 媒体**。分支所有者构建的发布压缩包如果在其机器上
本地生成过动画，可能会包含这些动画；由构建并发布该版本的人对此负责。

## 从源码构建

上游的标准说明依然适用：

1. 安装 Python 3.13+、[PDM](https://pdm-project.org/en/latest/) 和
   [Just](https://github.com/casey/just)；
2. `pdm install`；
3. `just start` —— 运行，`just win32` —— 构建 Windows 安装程序和便携版。

关于本分支的说明：

- 弹窗动画**不在仓库中**（它们是 HUAWEI 媒体）。在构建带动画的发行版之前，
  先生成它们：`python scripts/fetch_popup_clips.py --all --jobs 8`
  （需要 PATH 中有 `ffmpeg`，以及 `Pillow`、`numpy`）。没有它们应用也能构建和运行；
- 本分支也曾在普通虚拟环境中构建：
  `python -m venv .venv`，安装依赖，然后
  `python -m pip install pyinstaller`，再执行
  `pyinstaller scripts/windows/openfreebuds_portable.spec`（便携版）或
  `pyinstaller scripts/windows/openfreebuds.spec` + `makensis`（安装程序）；
- 测试：`python -m pytest openfreebuds/test openfreebuds/driver/huawei/test openfreebuds_qt/tray/test_battery.py`。

## 许可证与致谢

- 应用基于 **GPL-3.0** 分发，见 [LICENSE](./LICENSE)。
  本分支沿用与上游相同的许可证。
- **原始项目：** <https://github.com/melianmiko/OpenFreebuds>，
  作者 MelianMiko。如果喜欢这个应用 —— 请支持原作者。
- **分支作者：** [MrRedFoxxx](https://github.com/MrRedFoxxx)。

### 本分支修改的使用

分支作者**不主张**对这里所做修改的任何额外权利。MelianMiko（原作者）——
以及任何其他人 —— 都可以在 GPL-3.0 条款下使用、复制、修改、合并、发布和
分发本分支的任何部分，无需单独许可。欢迎署名，但除许可证要求之外并不强制。
