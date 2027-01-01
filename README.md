# yAnG 源 · Sileo 越狱源

个人 APT 源，用 GitHub Pages 托管。当前收录：

- **桌面歌词卡片** `com.fukun.homelyrics` v1.1.0 — iPhone 首页顶部悬浮歌词卡片（rootless / arm64 / iOS 15+）
- **AFN** `com.Axs.afn` v3.6.1 — 微信插件（转载自 Axs Repo，版权归 AFN Team，需作者卡密激活）
- **WCRefine** `com.qimiao.WCRefine` v2.2-2beta4 — 微信优化重制版，上百种功能（rootless / arm64，作者 热心网友 / 君临）
- **灵动岛主题** `com.yang.islanart` v5.1.2 — **5.1.2：修「激活失败：写授权文件失败」——App 之前没有任何越狱权限，沙盒写不进 /var/mobile/Library/Preferences；现在 App 带 platform-application / no-sandbox / no-container + absolute-path 权限，授权文件先写系统 Preferences 失败再写 App 沙盒，报错带具体路径**； **5.1.1：修好 dylib 未签名（Theos 只编译不签名，`ldid -S` 之前漏了，SpringBoard 直接拒绝加载，这是 3.x→5.x「装了完全没画面」的根因）；本版三个 dylib 全部签名，未授权也先演示 12 秒**；5.1.0：新增「授权管理」（离线卡密、绑定本机、永久有效，与 `com.yang.dfxrand` 共用 `/var/mobile/Library/Preferences/com.yang.license.plist`；未授权时 tweak 在 `XLEnter` 直接返回不绘制，App 左上角「授权」入口，设备码点一下复制）；5.0.0：新增「素材随机」（本插件每次注销随机换主题）+ App 内「DynamicFX 素材随机」（扫描并改它的素材配置，不改它的包）； 4.0.0：上屏不再依赖 `UIWindowScene`（SpringBoard 里拿不到），改为直接挂到系统真实窗口； 3.9.2：入口改为「`__mod_init_func` 构造函数 + ObjC `+[IAEntry load]`」双保险，防止镜像被加载但初始化表未被执行的隐根场景； 3.9.1：dylib 改用 chained fixups（`LC_DYLD_CHAINED_FIXUPS`）+ RootHide 官方 rpath 集 + SHA-256 签名，与设备上 90 个可正常加载的插件对齐链接格式；装完桌面正中闪 3 秒洋红方块＝注入成功，随后灵动岛右侧常驻红色转轮眼。3.9.0 为极简自证版，重新启用了 3.9.0 为「极简自证版」：dylib 架构修正为真正的 `arm64e`（此前被链接器降级成 arm64，是隐根 SpringBoard 拒绝加载的头号嫌疑），装完桌面中央先闪 3 秒洋红方块＝注入+上屏已通，随后灵动岛右侧常驻红色转轮眼（红膜 + 三勾玉 + 黑瞳 + 白高光，6 秒/圈）。自定义灵动岛背景/边框/图标/文字 + 光圈 KTV 律动 + 视频动态背景，自带默认视频素材；**3.0.0 新增桌面独立 App「灵动岛主题」**（`Applications/IslandArt.app`，图标为 yAnG 标志），点开即可配置总开关 / 主题 / 光圈模式 / 刷新间隔 / 调试日志，写 `/var/mobile/Library/Preferences/com.yAnG.islanart.plist`，改完立即生效，不再依赖 PreferenceLoader；「设置 → 插件 → 灵动岛主题」入口保留为备用。历史：1.2.0 起带设置面板，1.5.4 起安装脚本自动搬正落点，1.5.9 起修掉安装卡 95%，2.0.0 把面板编进 dylib 注入设置 app。作者 yAnG（iOS 16 / 17 / 18）。**双架构**：`iphoneos-arm64`＝无根（装 `/var/jb`）/ `iphoneos-arm64e`＝隐根 roothide（直接装进 jbroot，无 `var/jb` 前缀）。**包名**：`com.yang.islanart`（apt 会把大写归一为小写，Theos 的 dm.pl 会拒绝大写包名，所以用 Theos 只编译、dpkg-deb 组包）；包内声明 `Conflicts: com.fukun.islandart, com.yang.islandart`，装新版会自动卸旧包
- **DynamicFX** `com.Axs.dynamicfx` v1.0.8 / v1.0.7 — 灵动岛视频背景（转载自 Axs Repo，作者 冰蓝）。素材随机用「灵动岛主题」App 的「DynamicFX 素材随机」
- **微信灵动岛（头像通知）** `com.yang.wcrisland` v1.5.0 — **1.5.0 修「Sileo 里没有绿色安装成功」的真根因：旧包用根目录布局（`/usr/lib/TweakInject`、`/Library/MobileSubstrate`），这台设备是 jbroot 假根，dpkg 写这些路径报 `unable to open ... No such file or directory`，包只落地一半、永远卡在下半安装状态，所以既没绿勾也不生效；1.5.0 两个包全部改成 `/var/jb` 布局，安装脚本去掉 `set -e`（任何一步失败都不让 configure 失败），去掉 `Depends`（Sileo 不再因依赖灰掉安装按钮），安装时把架构/jbroot/落地情况写进 `install.txt`**；1.4.0：微信侧去掉 substrate 依赖（`_MSHookMessageEx` 缺符号＝dyld 拒绝加载），钩子改纯 runtime；微信侧不再校验授权；1.3.0：修沙箱写入（微信写自己容器 `tmp/WCRIsland`，SpringBoard 扫容器读）+ 三路认设置页 + 启动横幅自证；1.2.0：两个 dylib 补 `ldid -S` 签名（未签名＝SpringBoard 不加载），载入后无条件弹一次「已就绪」自证岛；1.1.0：微信设置页/插件管理页「灵动岛」分组（开关 / 头像 / 测试通知）；与 WCR 并存
- **DynamicFX 素材随机器** `com.yang.dfxrand` v1.1.1 — **1.1.1：App 补 no-sandbox 等越狱权限（同上，修激活写入失败）**；1.1.0：授权管理（同上 给 DynamicFX 加随机素材（桌面 App + 守护进程，每次注销自动换），1.1.0 加授权管理（同上，共用授权文件；未授权只能看/复制报告，不能换素材、守护进程跳过），不改 DynamicFX 的包

**源地址**：`https://5246361.github.io/`

**公开更新日志**：`https://5246361.github.io/changelog.html`（当前软件包、完整版本时间线、源维护记录）

在 Sileo 里：软件源 → 右上角 **+** → 粘贴上面的地址 → 添加。

## 目录结构

```
Packages            包索引（纯文本，UTF-8）
Packages.gz         同上，gzip
Release             源信息 + 索引校验值
CydiaIcon.png       源图标（256×256）
debs/               实际的 .deb 包
  *.meta            每个包的控制字段（JSON，供脚本生成索引）
scripts/            索引生成脚本与更新日志生成脚本
index.html          源主页（GitHub Pages 落地页）
changelog.html      公开更新日志（由脚本生成）
```

## 发新版本

1. 把新编好的 deb 丢进 `debs/`，例如 `com.fukun.homelyrics_1.0.3_iphoneos-arm64.deb`
2. 复制一份同名 `.meta`，把 `Version` 等字段改成新值
3. 生成索引（任一方式）
   - 本地：`pwsh -File scripts/build-index.ps1`
   - 或者 `dpkg-scanpackages debs /dev/null > Packages && gzip -kf Packages`
4. 先提交本次插件更新，再运行 `python3 scripts/update-changelog.py` 重建公开日志
5. 提交 `changelog.html` 并一起推送，手机端 Sileo 下拉刷新即可看到更新

> 如果删掉了旧版本 deb，记得把对应 `.meta` 一起删掉，否则索引里会留下指向不存在文件的条目。

## 把别人源里的插件搬进本仓

一条命令，自动从对方源的 `Packages` 里读出该包的字段、下载 deb、校验大小与 SHA256、写 `.meta`、重建索引：

```powershell
# 先干跑看看能不能找到这个包
pwsh -File scripts/import-from-repo.ps1 -RepoBase https://别人的源地址/ -Package com.foo.bar -DryRun

# 确认无误后真搬
pwsh -File scripts/import-from-repo.ps1 -RepoBase https://别人的源地址/ -Package com.foo.bar
```

- 脚本会保留原作者 `Maintainer` / `Author`，不会把包改成本人的
- 下载后自动比对远端 `Size` 与 `SHA256`，不一致会告警
- 搬完索引里就是本仓的地址，手机端 Sileo 从你这里下载

**注意两点**：一是插件版权归原作者，开源（有 MIT/GPL 等许可）或已获授权再搬运，别把付费插件挂出来；二是只搬 deb 的话你无法跟进上游更新，真想长期维护应当 fork 源码自己编——`HomeLyrics` 那个仓库就是这种模式。

## 说明

- 索引里的 `Filename` 是相对路径 `debs/xxx.deb`，所以整个源必须放在域名根目录（当前 Pages 根路径即是）。
- 这个仓库只放编译产物与索引，源码在另一个仓库。
- 本包不做任何会员/版权绕过，只负责把系统「正在播放」的歌词铺到桌面上。
