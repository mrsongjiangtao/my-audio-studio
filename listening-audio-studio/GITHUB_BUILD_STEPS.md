# 在线生成 Windows 安装包

这个方法不需要你本地安装 Python，也不需要 Windows 电脑配置环境。

需要一个 GitHub 账号。

## 第一步：登录 GitHub

打开：

```text
https://github.com
```

登录你的账号。没有账号就注册一个。

## 第二步：新建仓库

点击右上角 `+`，选择：

```text
New repository
```

仓库名可以写：

```text
listening-audio-studio
```

选择：

```text
Private
```

然后点击：

```text
Create repository
```

## 第三步：上传项目文件

进入刚创建的仓库页面，点击：

```text
uploading an existing file
```

把 `listening-audio-studio` 文件夹里的所有文件拖进去。

注意：要拖文件夹里面的内容，不要只拖 zip。

上传后点击：

```text
Commit changes
```

## 第四步：开始在线打包

进入仓库上方的：

```text
Actions
```

左侧选择：

```text
Build Windows Installer
```

点击右侧：

```text
Run workflow
```

再点绿色按钮：

```text
Run workflow
```

等待几分钟。

## 第五步：下载安装包

构建完成后，点进最新的构建记录。

页面底部会有：

```text
Artifacts
```

下载：

```text
听力音频工坊-Setup
```

下载后解压，里面就是：

```text
听力音频工坊-Setup.exe
```

这个 exe 就是最终安装包，可以发给普通用户。
