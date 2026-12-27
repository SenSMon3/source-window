# Source Window

文档改过之后，用 `source-window check` 检查旧引用是否还有效。支持 Markdown 和纯文本。

```diff
- Refunds reach the original payment method within ten business days.
+ Refunds reach the original payment method within three business days.
```

这两句分别出自两版 `returns.md` 的第 4 行。[旧版](examples/v1/returns.md#L4)写的是十个工作日，[新版](examples/v2/returns.md#L4)改成了三个。文件链接还能打开，`source-window check` 会报 `changed`，因为原句已经找不到了。

[核对退款条款](https://sensmon3.github.io/demos/refund/?lang=zh) · [对比六种改动](https://sensmon3.github.io/source-window/?lang=zh) · [检索结果](https://sensmon3.github.io/source-window/?lang=zh#results) · [English](README.md)

## 核对保存过的搜索结果

需要 Python 3.11 或更新版本，SQLite 要支持 FTS5。在仓库根目录运行，不需要模型或密钥。

```sh
python -m pip install .
source-window index examples/v1
source-window search "refunds" --limit 1 > saved.json
source-window index examples/v2
source-window check saved.json
source-window ask "How long do refunds take?"
```

`saved.json` 里存的是 v1 的引用。最后一条命令从 SQLite 读取 v2 的第 4 行。

> Refunds reach the original payment method within three business days.

| `check` 返回值 | 含义 |
| --- | --- |
| `unchanged` | 文件、行号和原文都没变。 |
| `moved` | 原句还在同一个文件里，换了位置，只找到一处。 |
| `renamed` | 原路径消失了，只有一个文件和旧文件内容完全相同。 |
| `ambiguous` | 有好几个可能的位置，需要人工确认。 |
| `changed` | 文件还在，原句已经找不到了。 |
| `removed` | 原路径消失了，也没有内容相同的文件。 |
| `invalid` | 引文与标注的原始版本不符。 |

确认引用前，最好连同小标题一起看。同一句话从“退货”移到“预售”下面，适用范围可能已经变了。

## 切换版本

默认数据库是当前目录下的 `library.sqlite`。请把数据库放在待检索的目录之外。要换数据库，在子命令前加 `--db PATH`。

- `history` 列出版本 ID。
- `diff OLD_ID` 列出改动过的文件。
- `checkout ID` 切换当前版本，保留后续历史。

导入时，写入所有文件和切换版本在同一个事务里完成。每个版本单独建一张 FTS5 表，之后改文档不会影响旧版本的 BM25 分数。

## 用中文查英文手册

启动本机的 Ollama，装好 `bge-m3`，继续使用刚才导入的 v2。

```sh
source-window embed
source-window search "退款到原支付方式需要多久？" --ranking dense
source-window search "退款到原支付方式需要多久？" --ranking hybrid
```

上面两种 `--ranking` 选项都会输出排名明细。要保存供 `check` 使用的引用，去掉 `--ranking`。

在 [12 道核验题](evaluation/README.md)里，BGE-M3 有 11 道把目标段落排到了第一位，混合检索有 10 道，FTS5 有 8 道。加上开发集的 24 道题，可以[查看全部 36 道题的排名](https://sensmon3.github.io/source-window/?lang=zh#results)。

### 让模型选一句原文

`ask` 默认按词语重合程度选句。也可以接支持 JSON Schema 的 Chat Completions 服务。这里用 [Model Ferry](https://github.com/SenSMon3/model-ferry) 的 `local-chat` 路由。

```sh
source-window ask "How long do refunds take?" --embed-model bge-m3 --chat-url http://127.0.0.1:8311/v1 --model local-chat
```

模型会收到问题和最多 12 行候选文本，可以选一个编号，也可以放弃。程序按编号从 SQLite 读取原句。模型选错行时，引文一字不差也会答非所问。处理私有文档请选可信服务。服务要求 Bearer 密钥时再设置 `SOURCE_WINDOW_TOKEN`。

## 容量和格式限制

导入 UTF-8 编码的 `.md` 和 `.txt` 文件，单文件上限 2 MB，整个文档集上限 32 MB。程序会跳过隐藏路径和符号链接，统一换行符。解析 Markdown 时用井号识别标题，按空行分段。超过 480 个字符的行仍可核对引用，`ask` 选句时会跳过。

没变的正文和向量可以复用。向量缓存按模型摘要和带标题的段落内容区分。检索时在内存里扫描向量，适合手册这样的小型文档库。保留的版本越多，磁盘占用也越大。

## HTTP 服务和测试

先导入一个目录。服务会以只读方式打开已有数据库，没有鉴权，请只监听本机地址。

```sh
python -m pip install -e ".[server,dev]"
python -m pytest -q
python -m evaluation.demo
python -m uvicorn source_window.api:factory --factory --host 127.0.0.1 --port 8314
```

[接口示例](API.md)里有指定版本查询、模型配置和引用核对的用法。`evaluation.demo` 会更新[离线演示](docs/index.html)的数据。只跑引用检查相关的测试，见 [CONTRIBUTING.md](CONTRIBUTING.md)。

## 许可

原创代码采用 [PolyForm Noncommercial 1.0.0](LICENSE.md)。协议允许范围以外的商用需另行授权。适用范围和署名见 [NOTICE](NOTICE)。
