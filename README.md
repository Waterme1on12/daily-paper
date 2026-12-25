# The Daily Paper

每天早上把自己的新闻来源排成一页中文报纸。

- 改来源：在 My Collections 的 **News sources** 里改。没有连接时，用 `sources.txt`
- 改语言、条数、AI：编辑 `config.json`
- 手动出一期：`python paper.py`，结果在 `docs/index.html`
- 单篇中英对照：`python translate.py 文章网址`，结果在 `reading/`，不会发布
- 测试：`python -m unittest discover tests`

只需要 Python 3.11 以上，不用装其他套件。

## 使用 Claude Pro

`"provider": "claude-code"` 使用 Claude 订阅额度。在自己的电脑装好 Claude Code，运行 `claude setup-token`，把结果存为 GitHub repository secret `CLAUDE_CODE_OAUTH_TOKEN`。token 一年后到期，届时重新生成。不要把 token 写进任何文件。

## 换成本地 model

把 `config.json` 的 `ai` 改成下面这样，`model` 填自己的 model 名称：

```json
{
  "provider": "openai-compatible",
  "model": "你的-model",
  "base_url": "http://localhost:11434/v1"
}
```

Ollama、LM Studio、llama.cpp server 都提供这种接口。Ollama 的上下文长度要调到约 16K，否则新闻列表可能被截断。

GitHub 的服务器连不到你电脑上的 `localhost`。换成本地 model 后，要在自己的电脑上定时运行 `paper.py`，再推送 `docs`。

其他兼容的云端 API 也能用，key 放在环境变量 `LLM_API_KEY`。
`"provider": "none"` 则完全不用 AI，显示原标题。

## 新闻来源

GitHub secret `NEWS_SOURCES` 是 My Collections 的读取链接，在 My Collections 的 **News sources** 页面点 **Copy key** 取得。它只能读到来源的名称和网址。

来源贴网站的普通网址就行：报纸会自己找 RSS，找不到就试常见位置，再不行就从 Google News 读那个网站的标题。

读不到时会改用 `sources.txt`，报纸照常出。每个来源的读取结果写在 `docs/sources.json`，是公开的。

## 收藏到 My Collections

把 My Collections 网站的网址填进 `config.json` 的 `library_url`，每条新闻就会出现“收藏”。留空则不显示。收藏、评分和笔记只存在 My Collections，不会写进报纸。

## Widget

读取网站上的 `headline.json`：顶层的 `title`、`summary`、`source`、`url`、`image` 是头条，`why` 是推荐理由，`best` 表示适合做视频；`stories` 是全部新闻。
