# 维护 fjc.name

用中文与作者沟通，保留文章原有语言和措辞。公开网站使用 Python-Markdown、Jinja2、静态 HTML 和 CSS。首页沿用暖米白、朱砂红和回环插图，姓名、About Me 入口和栏目标题使用普通系统无衬线字体，姓名最大 2.75rem。两组文章组内按日期倒序排列。文章页使用系统无衬线字体，正文为 1rem 字号、1.5 倍行高，列表项之间不加空行。

## 修改内容

1. 先看 README.md 和 git status，保留工作区里作者未提交的改动。
2. 每次只处理作者指定的内容。栏目分别是 src/content/reviews（Retros）和 src/content/notes（Thoughts），个人介绍单独放在 src/content/about.md。分类和是否公开相互独立。
3. 新文先保留为草稿。作者明确指定公开发布的文章才可同时使用 visibility: public 和 published: true。私人记录、其他草稿、凭据和未获授权的公司资料不得放进公开站点仓库、构建产物或预览。私人站日后使用独立仓库。
4. 不擅自改写正文。保留已有日期、文件名、历史链接及标题锚点。所有网站源文件都在 src/。修改 src/content/、src/templates/ 或 src/static/ 后由脚本更新根目录的网页和资源，切勿直接编辑这些生成文件。
5. 运行 python src/build.py --pages 和 python -m unittest discover -s src/tests -v。检查文章、首页、对应分类和 feed.xml，涉及样式时检查桌面及手机宽度。
6. 仅暂存相关文件。检查暂存差异和生成文件清单。提交、推送和上线按照作者当次指令执行，考虑推送主分支是否会触发自动部署。上线后访问首页和指定文章，核对内容与链接。

GitHub Pages 从 main 根目录发布。提交时包含源码、构建脚本导出的网页、static/ 和 feed.xml。public/ 供本地预览，不提交。未经作者明确要求，不连接 Cloudflare，不改变域名、账号验证方式或仓库可见性。
