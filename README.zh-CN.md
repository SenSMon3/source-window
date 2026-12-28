# Source Window

Source Window 用来核对 Markdown 和纯文本里的引用。搜索时会记下文件路径、行号、原文和版本号。文档更新后，可以批量检查哪些引用还能用。

[English](README.md) · [在线演示](https://sensmon3.github.io/source-window/?lang=zh) · [HTTP 接口](API.md)

## 检查一条引用

在仓库根目录执行以下命令。需要 Python 3.11 或更高版本，SQLite 需要支持 FTS5。默认搜索在本地完成。

```sh
python -m pip install .
source-window index examples/v1
source-window search "refunds" --limit 1 > saved.json
source-window index examples/v2
source-window check saved.json
```

`saved.json` 保存了 [第一版 returns.md 的第 4～5 行](examples/v1/returns.md?plain=1#L4-L5)。[第二版](examples/v2/returns.md?plain=1#L4-L5) 把退款期限从十个工作日改成了三个。最后一条命令返回 `"status": "changed"`，`matches` 为空数组。

执行 `source-window ask "How long do refunds take?"` 可以查到新版原文。

> Refunds reach the original payment method within three business days.

### 看检查结果

`check` 为每条引用返回一个结果。原文改过，命令也能正常退出。写脚本时要读返回值里的 `status`。

| 状态 | 含义 |
| --- | --- |
| `unchanged` | 原位置的内容没变。 |
| `moved` | 同一文件里只有一处匹配，行号变了。 |
| `renamed` | 原路径不存在，另有一个文件的内容完全相同。 |
| `ambiguous` | 有多处匹配。 |
| `changed` | 文件还在，里面找不到这段原文了。 |
| `removed` | 原文件已删除，也没找到内容相同的文件。 |
| `invalid` | 引用和它标注的原始版本就对不上。 |

整段文字挪到别的章节，适用范围也可能跟着变。遇到 `moved` 时最好再看一眼小标题。[退款示例](https://sensmon3.github.io/demos/refund/?lang=zh) 里有一封仍在引用旧条款的回复草稿。

## 查历史版本

默认数据库是当前目录的 `library.sqlite`。把它放在待索引的目录之外。要指定其他位置，在子命令前加 `--db 路径`。

- `history` 列出版本号。`diff OLD_ID` 对比旧版和当前版本。
- `check saved.json --revision ID` 只查指定版本，不切换当前版本。
- `checkout ID` 切换版本，之后导入的版本仍然保留。

导入文件和切换版本在同一个事务里完成。每版单独建 FTS5 表，后来修改文档不会影响旧版的 BM25 分数。

## 用中文查英文手册

先启动 Ollama，确认已安装 `bge-m3`。下面仍然用第二版英文手册。

```sh
source-window embed
source-window search "退款到原支付方式需要多久？" --ranking dense
source-window search "退款到原支付方式需要多久？" --ranking hybrid
```

这两条命令输出检索排名。要保存给 `check` 用的引用，去掉 `--ranking`。在 [12 道测试题](evaluation/README.md) 里，BGE-M3 有 11 道把正确段落排在第一，混合检索有 10 道，FTS5 有 8 道。[逐条查看检索结果](https://sensmon3.github.io/source-window/?lang=zh#results)。

`ask` 默认按问题和原文的重合词选一句话。也可以让模型从最多 12 行候选原文里挑一句。下面用 [Model Ferry](https://github.com/SenSMon3/model-ferry) 转发，请选支持 JSON Schema 的 Chat Completions 服务。

```sh
source-window ask "How long do refunds take?" --embed-model bge-m3 --chat-url http://127.0.0.1:8311/v1 --model local-chat
```

问题和候选原文都会发给模型服务，查内部资料时要先确认能否外发。需要 Bearer 认证时设置 `SOURCE_WINDOW_TOKEN`。模型可以选一个编号，也可以放弃回答。程序按编号从 SQLite 取原文，模型仍可能选错行。

## 文件限制和 HTTP 服务

支持 UTF-8 编码的 `.md` 和 `.txt` 文件。单文件最多 2 MB，一次导入最多 32 MB。导入时跳过隐藏路径和符号链接，统一换行符，按井号标题和空行切分 Markdown。超过 480 个字符的行仍能核对引用，`ask` 会跳过这些行。

相同的文本和向量可以跨版本复用。向量检索在内存里逐条比较。

先导入一个目录再启动只读接口。服务没有身份验证，建议只监听本机。

```sh
python -m pip install -e ".[server,dev]"
python -m pytest -q
python -m uvicorn source_window.api:factory --factory --host 127.0.0.1 --port 8314
```

[开发环境](CONTRIBUTING.md) · [离线演示](docs/index.html)（运行 `python -m evaluation.demo` 更新数据）

## 许可

原创代码采用 [PolyForm Noncommercial 1.0.0](LICENSE.md)。协议允许范围以外的商用需另行授权。适用范围和署名见 [NOTICE](NOTICE)。
