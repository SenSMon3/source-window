# Source Window

用命令行核对答案里的引用。Source Window 把 Markdown 和文本文件的每次导入都存进 SQLite，之后还能查到当时引用了哪一版、哪几行。

[English](README.md) · [逐条对比 6 种改动](https://sensmon3.github.io/source-window/?lang=zh) · [查看 36 次检索](https://sensmon3.github.io/source-window/?lang=zh#results)

## 同一个文件，同一行，退款期限变了

```diff
- Refunds reach the original payment method within ten business days.
+ Refunds reach the original payment method within three business days.
```

上面两句都在 `returns.md` 第 4 行。先从[旧手册](examples/v1/returns.md#L4)保存搜索结果，再导入[新手册](examples/v2/returns.md#L4)核对。

需要 Python 3.11 或更高版本和带 FTS5 的 SQLite。这个例子不需要模型或密钥。

```sh
python -m pip install .
source-window index examples/v1
source-window search "refunds" --limit 1 > saved.json
source-window index examples/v2
source-window check saved.json
source-window ask "How long do refunds take?"
```

核对结果是 `changed`。最后一条命令会从 v2 的 `returns.md` 第 4 行读出新规定。

> Refunds reach the original payment method within three business days.

默认数据库是当前目录的 `library.sqlite`。要换文件，在子命令前加 `--db PATH`。`history` 列出版本标识，`diff OLD_ID` 显示文件变动，`checkout ID` 切换当前版本并保留后续历史。

| 结果 | 含义 |
| --- | --- |
| `unchanged` | 文件、行号和原文都没变。 |
| `moved` | 原句还在同一个文件里，位置变了，只匹配到一处。 |
| `renamed` | 旧路径消失，另有且仅有一个文件与旧文件内容完全相同。 |
| `ambiguous` | 有多个可能的位置，需要人工判断。 |
| `changed` | 文件还在，找不到完全相同的原句。 |
| `removed` | 路径已消失，也没有相同内容的文件。 |
| `invalid` | 引文本身就和原始版本对不上。 |

## 跨语言检索

启动本地 Ollama 并安装 `bge-m3` 后，沿用前面的 v2 文档库。

```sh
source-window embed
source-window search "退款到原支付方式需要多久？" --ranking dense
source-window search "退款到原支付方式需要多久？" --ranking hybrid
```

默认搜索结果可以直接交给 `check`。指定上面任一种 `--ranking` 后，输出的是排名明细。在 12 道[核验题](evaluation/README.md)里，向量检索有 11 道把目标段落排在第一位，混合检索有 10 道，FTS5 有 8 道。

`ask` 默认按词语重合程度选句。也可以让支持 JSON Schema 的 Chat Completions 服务来选。下面用的是 [Model Ferry](https://github.com/SenSMon3/model-ferry) 的 `local-chat` 路由。

```sh
source-window ask "How long do refunds take?" --embed-model bge-m3 --chat-url http://127.0.0.1:8311/v1 --model local-chat
```

模型会收到问题和最多 12 行候选文本，可以选一个编号，也可以放弃。最终展示的引文从 SQLite 读取。原文对得上，答案也可能跑题。处理私有材料时请用可信端点，只有服务要求 Bearer 密钥时才需要设置 `SOURCE_WINDOW_TOKEN`。

## 文档和版本怎么存

每次导入会读取 UTF-8 的 `.md` 和 `.txt` 文件，跳过隐藏路径和符号链接，统一换行符。单文件上限 2 MB，整个文档集上限 32 MB。请把数据库放在源文件夹之外。导入内容和当前版本指针会在同一个事务中写入。

每个版本有独立的 FTS5 表，后续修改不会改变旧版本的 BM25 分数。正文和向量可以复用，向量按模型摘要和包含标题的段落文本索引。检索会在内存里扫描向量，适合手册这类小型文档库。保留的版本越多，占用的磁盘空间就越大。

Markdown 解析支持井号标题和空行分段。长行会原样保留，方便核对引文，但选句时会跳过超过 480 个字符的行。同一句话移到另一个标题下，意思也可能变，确认前记得看上下文。

## HTTP 接口和测试

```sh
python -m pip install -e ".[server,dev]"
python -m pytest -q
python -m evaluation.demo
python -m uvicorn source_window.api:factory --factory --host 127.0.0.1 --port 8314
```

先为一个文件夹建立索引。HTTP 服务会以只读方式打开已有数据库。服务没有鉴权，请只监听本机地址。[接口示例](API.md)包括模型配置、指定版本查询和引用核对。`evaluation.demo` 会更新[离线演示](docs/index.html)的数据。

## 许可

原创代码采用 [PolyForm Noncommercial 1.0.0](LICENSE.md)。协议允许范围以外的商用需另行授权。适用范围和署名见 [NOTICE](NOTICE)。
