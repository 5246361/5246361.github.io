# yAnG 源 · Sileo 越狱源

个人 APT 源，用 GitHub Pages 托管。当前收录：

- **桌面歌词卡片** `com.fukun.homelyrics` v1.0.2 — iPhone 首页顶部悬浮歌词卡片（rootless / arm64 / iOS 15+）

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

## 说明

- 索引里的 `Filename` 是相对路径 `debs/xxx.deb`，所以整个源必须放在域名根目录（当前 Pages 根路径即是）。
- 这个仓库只放编译产物与索引，源码在另一个仓库。
- 本包不做任何会员/版权绕过，只负责把系统「正在播放」的歌词铺到桌面上。
