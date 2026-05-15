# 听力音频工坊

一个 Windows 离线文本转 MP3 工具。

用户可以输入文本、选择 Windows 系统已有音色、调整语速、试听，并生成 MP3 文件。

## 给最终使用者

最终使用者只需要安装：

```text
听力音频工坊-Setup.exe
```

安装后从桌面或开始菜单打开软件即可。

最终使用者不需要安装：

```text
Python
ffmpeg
pip
OpenAI API Key
开发工具
```

软件会自动扫描当前 Windows 电脑里已经安装的系统音色。不同电脑的音色列表可能不同。

## 给打包的人

因为当前项目是在 macOS 上生成的，真正的 Windows 安装包需要在 Windows 10 或 Windows 11 电脑上构建一次。

最简单做法：双击下面这个文件：

```text
DOUBLE_CLICK_BUILD_INSTALLER.bat
```

它会自动准备 Python、Inno Setup、ffmpeg，并生成最终安装包。

如果失败，窗口不会一闪而过；同目录会生成：

```text
build_log.txt
```

把这个日志文件发给开发者即可。

如果一键脚本失败，再按下面的手动方式处理。

## 手动构建方式

构建电脑需要安装两个软件：

1. Python
2. Inno Setup

### 第一步：安装 Python

打开下面地址：

```text
https://www.python.org/downloads/windows/
```

下载 Python 3.11 或 3.12。

安装时一定要勾选：

```text
Add python.exe to PATH
```

然后点击 Install Now。

### 第二步：安装 Inno Setup

打开下面地址：

```text
https://jrsoftware.org/isdl.php
```

下载并安装 Inno Setup。

安装时一路 Next 即可。

### 第三步：构建安装包

把整个 `listening-audio-studio` 文件夹复制到 Windows 电脑。

进入这个文件夹，双击：

```text
build_windows.bat
```

脚本会自动完成这些事情：

```text
安装 Python 依赖
下载 ffmpeg.exe
打包 听力音频工坊.exe
生成安装包 听力音频工坊-Setup.exe
```

完成后，安装包在：

```text
installer_output\听力音频工坊-Setup.exe
```

把这个安装包发给最终使用者即可。

## 如果构建失败

最常见原因：

1. Python 安装时没有勾选 `Add python.exe to PATH`
2. 电脑不能访问网络，导致 ffmpeg 下载失败
3. 没有安装 Inno Setup，所以只能生成 exe 文件夹，不能生成安装包

如果失败，把构建窗口里的错误截图发给开发者。

## 项目结构

```text
src\app.py                    主程序
requirements.txt              Python 依赖
build_windows.bat             一键构建脚本
tools_download_ffmpeg.ps1     ffmpeg 下载脚本
app.spec                      PyInstaller 打包配置
installer\setup.iss           Inno Setup 安装包配置
vendor\                       构建时放 ffmpeg.exe
```

## 软件限制

这个版本使用 Windows 系统自带音色，不自带额外音色。

如果用户电脑里只有少量音色，软件里也只会显示这些音色。需要更多音色时，可以在 Windows 设置中安装更多语言和语音包。
