#!/usr/bin/env python3
"""从当前 Packages 与 Git 提交历史生成公开的 yAnG 源更新日志。"""
from __future__ import annotations

import argparse
import html
import re
import subprocess
from collections import OrderedDict
from datetime import datetime
from pathlib import Path


def run_git(repo: Path, *args: str) -> str:
    return subprocess.run(
        ["git", "-C", str(repo), *args],
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    ).stdout.decode("utf-8")


def parse_packages(text: str) -> list[dict[str, object]]:
    result = []
    for raw in re.split(r"\n\s*\n", text.strip()):
        fields: dict[str, object] = {}
        last_key = ""
        for line in raw.splitlines():
            if line.startswith((" ", "\t")) and last_key:
                previous = fields.get(last_key, "")
                fields[last_key] = str(previous) + "\n" + line.strip()
                continue
            if ":" not in line:
                continue
            key, value = line.split(":", 1)
            last_key = key.strip()
            fields[last_key] = value.strip()
        if fields.get("Package"):
            result.append(fields)
    return result


def commit_kind(subject: str) -> tuple[str, str]:
    lower = subject.lower()
    if lower.startswith(("docs:", "chore:")) or "release" in lower or "index" in lower or "清理" in subject or "补回" in subject:
        return "源维护", "maintenance"
    if re.search(r"\d+\.\d+", subject):
        return "版本更新", "release"
    if any(word in subject for word in ("新增", "收录", "搬运", "add ", "feat:")):
        return "插件收录", "added"
    return "源维护", "maintenance"


def package_url(url: str) -> str:
    if re.match(r"^https?://", url):
        return url
    return "https://5246361.github.io/" + url.lstrip("/")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    default_repo = Path(__file__).resolve().parent.parent
    parser.add_argument("--repo", type=Path, default=default_repo, help="Git 仓库根目录")
    parser.add_argument("--output", type=Path, default=None, help="输出 HTML；默认 <repo>/changelog.html")
    args = parser.parse_args()
    repo = args.repo.resolve()
    output = (args.output or repo / "changelog.html").resolve()

    packages = parse_packages((repo / "Packages").read_text(encoding="utf-8"))
    history_raw = run_git(repo, "log", "--reverse", "--date=iso-strict", "--pretty=format:%H%x1f%ad%x1f%s")
    commits = []
    for line in history_raw.splitlines():
        commit_id, date, subject = line.split("\x1f", 2)
        files = [x for x in run_git(repo, "diff-tree", "--root", "--no-commit-id", "--name-only", "-r", "-z", commit_id).split("\0") if x]
        commits.append({"id": commit_id, "date": date, "subject": subject, "files": files})
    commits.reverse()
    head = run_git(repo, "rev-parse", "HEAD").strip()

    grouped: OrderedDict[str, list[dict[str, object]]] = OrderedDict()
    for stanza in packages:
        grouped.setdefault(str(stanza["Package"]), []).append(stanza)

    cards = []
    for package_id, stanzas in grouped.items():
        latest = stanzas[-1]
        name = html.escape(str(latest.get("Name", package_id)))
        description = html.escape(str(latest.get("Description", ""))).replace("\n", "<br>")
        versions = []
        for stanza in stanzas:
            version = html.escape(str(stanza.get("Version", "未知")))
            arch = html.escape(str(stanza.get("Architecture", "未知")))
            filename = package_url(str(stanza.get("Filename", "")))
            versions.append(
                f'<div class="version"><span><b>v{version}</b><small>{arch}</small></span>'
                f'<a href="{html.escape(filename, quote=True)}" target="_blank" rel="noreferrer">下载 deb</a></div>'
            )
        depiction = str(latest.get("Depiction", ""))
        depiction_link = ""
        if depiction:
            depiction_link = f' · <a href="{html.escape(package_url(depiction), quote=True)}">插件简介</a>'
        search_text = html.escape(" ".join([package_id, str(latest.get("Name", ""))] + [str(s.get("Version", "")) for s in stanzas]).lower(), quote=True)
        cards.append(f'''<article class="pkg searchable" data-search="{search_text}">
  <div class="pkg-head"><div><h3>{name}</h3><code>{html.escape(package_id)}</code></div><span class="count">{len(stanzas)} 个索引项</span></div>
  <div class="versions">{''.join(versions)}</div>
  <p class="desc">{description}</p>
  <p class="meta"><a href="#timeline">在时间线中查看更新</a>{depiction_link}</p>
</article>''')

    entries = []
    for commit in commits:
        kind, css_kind = commit_kind(commit["subject"])
        commit_id = commit["id"]
        subject = commit["subject"]
        files = commit["files"]
        date_text = commit["date"].replace("T", " ")
        file_preview = "、".join(files[:4]) + (" 等" if len(files) > 4 else "")
        details = ""
        if files:
            file_items = "".join(f"<li><code>{html.escape(path)}</code></li>" for path in files)
            details = f'''<details><summary>变更文件 {len(files)} 项：{html.escape(file_preview)}</summary><ul class="files">{file_items}</ul></details>'''
        search_text = html.escape(" ".join([subject, date_text, kind] + files).lower(), quote=True)
        entries.append(f'''<article class="entry searchable" data-search="{search_text}">
  <div class="entry-top"><time>{html.escape(date_text)}</time><span class="tag {css_kind}">{kind}</span></div>
  <h3>{html.escape(subject)}</h3>
  {details}
  <a class="commit" href="https://github.com/5246361/5246361.github.io/commit/{commit_id}" target="_blank" rel="noreferrer">提交 {html.escape(commit_id[:7])} →</a>
</article>''')

    generated = datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S %z")
    document = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="yAnG 源全部插件版本与源维护更新日志">
<title>更新日志 · yAnG 源</title>
<style>
:root {{ --bg:#0b1f18; --card:#123028; --card2:#0d271f; --line:#1e4a3c; --fg:#e8f5ef; --dim:#8fb3a6; --accent:#ff8a3d; --green:#62d7ae; }}
* {{ box-sizing:border-box; }}
body {{ margin:0; background:radial-gradient(1200px 600px at 50% -200px,#14453a 0%,var(--bg) 60%); color:var(--fg); font:15px/1.7 -apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif; }}
a {{ color:var(--accent); text-decoration:none; }} a:hover {{ text-decoration:underline; }}
.wrap {{ max-width:860px; margin:0 auto; padding:38px 18px 72px; }}
.hero {{ padding:12px 0 22px; }} h1 {{ font-size:29px; margin:0 0 8px; }} h2 {{ font-size:20px; margin:34px 0 12px; }} h3 {{ font-size:16px; margin:0; }}
.sub,.desc,.meta {{ color:var(--dim); }} .meta {{ font-size:12.5px; margin-bottom:0; }}
.stats {{ display:flex; gap:8px; flex-wrap:wrap; margin:16px 0; }} .stat,.count,.tag {{ border:1px solid var(--line); border-radius:999px; padding:3px 10px; font-size:12px; color:var(--dim); background:rgba(0,0,0,.12); }}
.search {{ width:100%; border:1px solid var(--line); background:#091b15; color:var(--fg); border-radius:13px; padding:13px 15px; font:inherit; outline:none; }} .search:focus {{ border-color:var(--accent); }}
.actions {{ display:flex; gap:14px; flex-wrap:wrap; margin:14px 0; }}
.pkg,.entry {{ background:var(--card); border:1px solid var(--line); border-radius:16px; padding:17px; margin:12px 0; }}
.pkg-head {{ display:flex; justify-content:space-between; gap:12px; align-items:flex-start; }} code {{ font-family:ui-monospace,SFMono-Regular,Menlo,monospace; font-size:12px; color:#b8d8cb; word-break:break-all; }}
.pkg-head code {{ display:block; margin-top:4px; }} .count {{ white-space:nowrap; }}
.versions {{ margin:12px 0; }} .version {{ display:flex; justify-content:space-between; align-items:center; gap:12px; padding:9px 11px; background:var(--card2); border-radius:10px; margin-top:7px; }}
.version small {{ color:var(--dim); margin-left:10px; }} .version a {{ font-size:13px; white-space:nowrap; }} .desc {{ font-size:13px; }}
.entry {{ position:relative; }} .entry-top {{ display:flex; justify-content:space-between; align-items:center; gap:10px; margin-bottom:7px; }} time {{ color:var(--dim); font-size:12.5px; }}
.tag.release {{ color:#ffd2ad; border-color:#81512e; }} .tag.added {{ color:#a8f0d2; }} .tag.maintenance {{ color:#a8c8bc; }}
.entry h3 {{ margin-bottom:9px; }} .commit {{ display:inline-block; margin-top:9px; font-size:12.5px; }}
details {{ color:var(--dim); font-size:12.5px; }} summary {{ cursor:pointer; }} .files {{ margin:8px 0; padding-left:20px; max-height:240px; overflow:auto; }}
.empty {{ display:none; text-align:center; color:var(--dim); padding:24px; }} footer {{ margin-top:34px; padding-top:18px; border-top:1px solid var(--line); color:var(--dim); font-size:12.5px; text-align:center; }}
@media (max-width:560px) {{ .wrap {{ padding-top:24px; }} .pkg-head {{ display:block; }} .count {{ display:inline-block; margin-top:8px; }} .version {{ align-items:flex-start; }} .version small {{ display:block; margin-left:0; }} }}
</style>
</head>
<body><main class="wrap">
<header class="hero">
  <h1>yAnG 源 · 更新日志</h1>
  <div class="sub">当前软件包、完整版本时间线与源维护记录，全部公开展示。</div>
  <div class="stats"><span class="stat">{len(grouped)} 个软件包</span><span class="stat">{len(packages)} 个当前索引项</span><span class="stat">{len(commits)} 条历史提交</span></div>
  <div class="actions"><a href="index.html">← 返回源首页</a><a href="https://github.com/5246361/5246361.github.io/commits/main" target="_blank" rel="noreferrer">GitHub 提交历史 →</a></div>
  <input id="search" class="search" type="search" placeholder="搜索插件名、包名、版本或更新内容…" aria-label="搜索更新日志">
</header>
<div id="empty" class="empty">没有匹配的软件包或更新记录。</div>
<section id="packages"><h2>当前软件包</h2>{''.join(cards)}</section>
<section id="timeline"><h2>完整更新时间线</h2><p class="sub">按时间倒序；每条均可跳转至对应 GitHub 提交，包含未能用版本号概括的源维护变更。</p>{''.join(entries)}</section>
<footer>基于提交 <a href="https://github.com/5246361/5246361.github.io/commit/{head}" target="_blank" rel="noreferrer">{html.escape(head[:7])}</a> 生成 · {html.escape(generated)}<br>以后每次插件更新提交后运行 <code>python3 scripts/update-changelog.py</code> 重建本页，再提交推送。</footer>
</main>
<script>
const input=document.getElementById('search'), items=[...document.querySelectorAll('.searchable')], empty=document.getElementById('empty');
input.addEventListener('input',()=>{{ const q=input.value.trim().toLowerCase(); let visible=0; items.forEach(el=>{{ const show=!q||el.dataset.search.includes(q); el.style.display=show?'':'none'; if(show) visible++; }}); empty.style.display=visible?'none':'block'; }});
</script></body></html>'''
    document = "\n".join(line.rstrip() for line in document.splitlines()) + "\n"
    output.write_text(document, encoding="utf-8", newline="\n")
    print(f"已生成 {output}：{len(grouped)} 个软件包，{len(packages)} 个索引项，{len(commits)} 条提交记录")


if __name__ == "__main__":
    main()
