# fjc.name

Jiacheng Feng 的公开个人网站。Markdown 存放正文，Jinja2 生成静态 HTML，所有样式、字体和回环插图都随站点提供。阅读记录沿用旧站的 Google Sheets 嵌入，需要网络访问。

## 日常写作

打开 [src/content/](src/content/) 就可以改文章和个人介绍。其他手写网站源码统一放在 [src/](src/) 下。根目录的网页、`feed.xml` 和 `static/` 是生成结果，下次构建发布时会被覆盖。

| 内容 | 编辑位置 |
| --- | --- |
| About Me | [src/content/about.md](src/content/about.md) |
| Retros · 年度、年中和职业阶段回顾 | [src/content/reviews/](src/content/reviews/) |
| Thoughts · 随笔和阅读记录 | [src/content/notes/](src/content/notes/) |
| 历史阅读记录，保留存档 | [src/content/archive/](src/content/archive/) |

这个仓库公开可见。草稿和私人内容保存在仓库外，`published: false` 只控制网页生成。交给 Codex 发布时，指定要发布的文件即可。

## 预览

检出仓库后可以直接打开根目录的 `index.html`。GitHub Pages 从 `main` 根目录发布，这些网页由 Python 生成。

## 从源码构建

使用 Python 3.11 或更高版本。在项目根目录打开 PowerShell。

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r src/requirements.txt
.venv\Scripts\python.exe src/build.py
.venv\Scripts\python.exe -m unittest discover -s src/tests -v
```

macOS 或 Linux 下运行以下命令。

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r src/requirements.txt
.venv/bin/python src/build.py
.venv/bin/python -m unittest discover -s src/tests -v
```

重建只需运行 `python src/build.py`，使用上面虚拟环境里的 Python。每次构建会替换整个 `public/`。本地若需要 HTTP 访问，运行 `python -m http.server 8000 --bind 127.0.0.1 --directory public`，打开 [本地首页](http://127.0.0.1:8000/)。

## 文章格式

每篇文章对应一个文件，例如 `src/content/notes/2027-01-02-choosing-problems.md`。文件开头是 Python-Markdown 的简单元数据，每行一个字段，值不用引号。下面是不会输出的草稿示例。

```markdown
---
title: Choosing Problems
date: 2027-01-02
visibility: public
published: false
---

## 开头

第一段。
```

文件名使用小写英文、数字和连字符。可加与日期相同的前缀。公开且已获准发布时才把 `published` 设为 `true`。日期只控制排序和链接，不控制定时上线。文章可用表格、代码块及多层列表，嵌套每层缩进四个空格。正文小标题从二级开始，文章标题由模板生成。

首页按 Retros 和 Thoughts 分组，各组内按日期倒序列出公开文章。个人简介和联系信息都在 About Me。上下篇导航和 Atom 订阅源仍按全部文章的时间排序。原 essays 目录的文章已分到两组，旧分类网址会显示完整目录。上例的网址路径为 `/thoughts/2027/01/02/choosing-problems.html`。保留日期和文件名即可跨栏目搬迁，旧链接不变。

## 维护

- `src/templates/` 管理布局，`src/static/style.css` 管理阅读样式。字体许可见 `src/static/fonts/`。
- `src/static/ring.svg` 使用 B 款朱砂曲线。要添加公开图片，在构建脚本的资源清单里加入经确认的文件名，检查生成页面中的相对路径。
- 只把确认可以公开的资料纳入仓库。原始 Markdown 支持嵌入 HTML，只接受可信内容。构建过滤不保护 Git 历史或仓库本身。
- 发布到 GitHub Pages 前，运行 `python src/build.py --pages`，再运行 `python -m unittest discover -s src/tests -v`。构建脚本把网页、订阅源和已选的静态资源同步到仓库根目录。检查并一起提交源码与生成的 HTML、`feed.xml`、`static/`，不要提交 `public/`。只修改 Markdown 后直接推送不会自动重建网页。
- `_config.yml` 排除源码和阅读存档，仓库中的文件本身仍公开。推送到 `main` 会触发 GitHub Pages 发布。当前没有接入 Cloudflare 自动部署。

## 历史来源

8 篇公开文章及 About Me 来自 [旧仓库](https://github.com/fjc-oai/fjc-oai.github.io/tree/47f1d1d4f3a0bbbb60cfba22e879a61755e3e27c)。保留日期、既有文章路径、正文和阅读表格。迁移时修正了列表缩进、标题层级及链接空格，去掉了旧主题的访客地图与评论脚本。早期独立的论文笔记原样保存在 `src/content/archive/old_papers.md`，不加入文章目录。
