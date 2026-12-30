# Pingu Desktop 2.0

Windows 10 / 11 x64 桌面宠物 · [下载安装程序](https://github.com/EvenWang1223/pingu-pet2.0/raw/refs/heads/main/PinguSetup.exe) · [校验 SHA-256](SHA256SUMS)

![从左到右依次为学习、工作、健身、跟随。模拟打字时向右上看。](Preview.gif)

### 安装和更新

先右键第一版，选择 Quit。下载并核对校验值后运行 PinguSetup.exe，确认后会更新当前用户目录下的 `%LOCALAPPDATA%\PinguDesktop\Pingu.exe`，创建桌面和开始菜单快捷方式并启动。无需管理员权限，不添加开机启动项。安装包未签名，Windows 可能提示未知发布者。卸载时先 Quit，再删除上述文件夹和两个快捷方式。

### 和 Pingu 互动

点头部或右键打开菜单，拖动身体改变位置。单击身体拍翅，双击伸嘴，三击组合动作，连击间隔不超过 320 毫秒。点计时条或 Stop 结束模式，Quit 退出。

| 模式 | 时长 | 动作 |
| --- | --- | --- |
| Study | 25 分钟 | 在白桌上用绿色铅笔在蓝色本子上写画 |
| Work | 50 分钟 | 在白桌前交替敲笔记本电脑键盘 |
| Fitness | 5 分钟 | 双臂从屈肘到伸直，反复举起参考图中的红色杠铃 |
| Follow | 5 分钟 | 侧身迈步，靠近光标后停下，时间到后休息 |

打字时，头和眼睛按光标相对位置转向，身体动作和计时照常进行。约 1.35 秒没有继续打字就逐渐收回视线。移动、点击、滚轮均不触发。头部按有限角度转动，超出范围时会看向该方向的最大角度。

程序在后台接收 Windows Raw Input 键盘事件，仅在本地判断按键类别，不还原、保存或上传输入内容。字母、数字、空格、常用标点等按键可触发，过滤 Ctrl、Alt 和 Win 组合键。依据物理按键判断，游戏中的字母键也可能触发。菜单、拖拽和短暂休息期间暂停响应。

### 构建与验证

在 Linux x86-64 安装 GCC、GNU binutils、Python 3、Pillow 和 libcairo.so.2。使用仓库的预渲染 PNG 即可构建。运行以下命令，最后一步生成演示动图，另需 ImageMagick。

```sh
python3 build.py
sh test.sh
sh preview.sh
```

model.py 和 render.py 是第二版新增动画的 Blender 4.3 脚本，可用 blender -b -P render.py 重渲染。第一版保留的点击、待机、眨眼和休息帧随源码提供。

测试使用模拟时钟、键鼠事件和系统调用，演示字体为替代字体。实际 Windows 安装、后台输入、缩放和多屏行为尚待真机验证。

非官方同人项目，角色权利归原权利人所有。
