# yAnG 源 · Sileo 越狱源

个人 APT 源，用 GitHub Pages 托管。当前收录：

- **桌面歌词卡片** `com.fukun.homelyrics` v1.1.0 — iPhone 首页顶部悬浮歌词卡片（rootless / arm64 / iOS 15+）
- **AFN** `com.Axs.afn` v3.6.1 — 微信插件（转载自 Axs Repo，版权归 AFN Team，需作者卡密激活）
- **WCRefine** `com.qimiao.WCRefine` v2.2-2beta4 — 微信优化重制版，上百种功能（rootless / arm64，作者 热心网友 / 君临）
- **灵动岛主题** `com.yang.islanart` v1.5.8 — 自定义灵动岛背景/边框/图标/文字 + 光圈 KTV 律动 + 视频动态背景，自带默认视频素材；1.2.0 起带设置面板（设置 → 灵动岛主题），1.3.1 起安装后自动重启设置进程让条目立即出现；1.5.4 起安装脚本用 find 找出自己的真实落点再统一搬正（jbroot / var-jb / TweakInject 全覆盖），日志写到「包根/Library/Application Support/IslandArtAssets/install.log」，插件加载后另写 `.loaded` 标记；作者 yAnG（iOS 16+，需 PreferenceLoader）。**双架构**：`iphoneos-arm64`＝无根（装 `/var/jb`）/ `iphoneos-arm64e`＝隐根 roothide（直接装进 jbroot，无 `var/jb` 前缀，内置素材路径运行时推导）。**包名**：1.5.1 起固定 `com.yAnG.islanart`（含大写，Theos 的 dm.pl 会拒绝打包，所以用 Theos 只编译、dpkg-deb 组包）；包内声明 `Conflicts/Replaces: com.fukun.islandart, com.yang.islandart`，装新版会自动卸旧包

**源地址**：`https://5246361.github.io/`

在 Sileo 里：软件源 → 右上角 **+** → 粘贴上面的地址 → 添加。

## 目录结构

```
Packages            包索引（纯文本，UTF-8）
Packages.gz         同上，gzip
Release             源信息 + 索引校验值
CydiaIcon.png       源图标（256×256）
debs/               实际的 .deb 包
  *.meta            每个包的控制字段（JSON，供脚本生成索引）
scripts/            索引生成脚本
index.html          源主页（GitHub Pages 落地页）
```

## 发新版本

1. 把新编好的 deb 丢进 `debs/`，例如 `com.fukun.homelyrics_1.0.3_iphoneos-arm64.deb`
2. 复制一份同名 `.meta`，把 `Version` 等字段改成新值
3. 生成索引（任一方式）
   - 本地：`pwsh -File scripts/build-index.ps1`
   - 或者 `dpkg-scanpackages debs /dev/null > Packages && gzip -kf Packages`
4. 提交推送，手机端 Sileo 下拉刷新即可看到更新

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
