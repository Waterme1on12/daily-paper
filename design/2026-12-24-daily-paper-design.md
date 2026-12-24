# 每日个人报纸：设计

**目的**：每天早上把自己订阅的来源排成一页中文报纸。手机打开固定网址就能看，以后可以从个人统整 app 点进来，widget 显示头条。

**范围**
- 版面跟随 Alex Chen 的版本：报头和日期、带图头条、三栏新闻、"Also worth a click"。
- 读取过去 36 小时的 RSS、YouTube 和 GitHub releases，去重、去广告，选 7 条。
- 标题和摘要译成中文，链接指向原文。
- `translate.py` 把单篇文章做成逐段中英对照，只存在本机，不发布。
- 不做：打印、登录、个人知识库（第二期）。

**做法比较**
1. GitHub Actions + 网页（选用）：电脑不用开，手机直接看；页面是公开的。
2. 本机运行 + 本地 model：不依赖云服务，但电脑要开着。
3. 只能在 Claude 里运行的 skill：最接近原版，但以后离不开 Claude。

**关键决定**
- AI 是可更换的零件：`claude-code`（用 Pro 订阅）、`openai-compatible`（Ollama 等）、`none`。只改 `config.json`。
- AI 不能使用任何工具，只返回编号、标题和摘要。链接和图片始终来自原始来源。
- AI 失败时用原标题照常出报，并在页脚注明。
- 所有来源都失败时报错，不覆盖上一期。
- widget 读取 `headline.json`。
- 只用 Python 标准库。

**实施步骤**：抓取和去重 → AI 接口 → 网页和 `headline.json` → 对照翻译 → 定时任务 → 真实样刊检查。
