# 本机接口与模型编排

## 请求与返回

先运行 `python3 run.py`。服务只监听 `127.0.0.1`。POST 请求头需要 `Content-Type: application/json` 和 `X-Talent: 1`。请求体最多 4 MiB，文本使用 UTF-8。错误返回 JSON 的 `error` 字段。

| 路径 | 主要字段 |
| --- | --- |
| GET `/api/view` | 可传 `job=J01&candidate=C01`。返回岗位、履历、能力库、所选岗位的匹配结果 `matches` 和同一候选人的跨岗位结果 `other`。前端仅在当前结果内筛选。 |
| POST `/api/extract` | `text` 为 JD，返回 `keys`，须再次确认。 |
| POST `/api/job` | `title`、`text`、`required` 和 `preferred`。后两项为能力键数组。核心至少一项，共至多十项，不可重复。 |
| POST `/api/resume` | `title` 与 `text`，或 `csv` 字符串。两列 CSV 表头为 `title,text`，最多 100 行材料。返回 `added` 和 `duplicate` 编号。 |
| POST `/api/generate` | `job`、`candidate`、`rev`、`mode`（brief 或 interview），可选 `use_model`。响应含 `summary`、`sections`、`text`、`source` 和修订号。客户端不能替换证据。 |
| POST `/api/review` | 当前岗位与履历编号、最新修订号、复核说明、状态与所有需要保留的修订。 |
| GET `/api/export?kind=template` | 下载批量导入模板。 |
| GET `/api/export?kind=evidence&job=J01&ids=C01,C03` | 按当前复核版本导出两份履历的全部能力行。省略 ids 则导出该岗位全库。CSV 含 UTF-8 BOM。 |

以下示例在新的模拟库上生成推荐理由。

```python
from urllib.request import Request, urlopen
import json

body = {"job": "J01", "candidate": "C01", "rev": 0, "mode": "brief"}
request = Request("http://127.0.0.1:8781/api/generate",
                  data=json.dumps(body).encode(),
                  headers={"Content-Type": "application/json", "X-Talent": "1"})
with urlopen(request) as response:
    print(json.load(response)["text"])
```

## 人工修改

`pending`、`followup`、`reviewed` 表示待复核、待补充与已复核。以下 POST 请求体将订单排查标记为待核实。

```json
{
  "job": "J01", "candidate": "C01", "rev": 0,
  "status": "followup", "note": "补问异常修正后的验证步骤",
  "corrections": {
    "order_check": {
      "state": "partial",
      "quote": "核对订单编号，排查重复记录",
      "explanation": "发现重复记录的过程明确，仍需确认修正是否有效。"
    }
  }
}
```

初版 `rev=0`。每次复核追加一个版本。`direct` 和 `partial` 的引文必须是原文中的连续片段，`missing` 要求空引文。复核说明最长 800 字，修订依据最长 400 字。空修订对象恢复自动判断并保留历史。若其他标签页已更新，旧版生成与提交返回 409，重新加载后再操作。

## 可选本机模型

默认运行完全使用本机规则与模板。若已有可信的本地服务支持下述协议，单独启动应用并指定其模型名和端口。

```sh
python3 run.py --model your-local-model --model-port 11434
```

只有点击推荐理由内的「使用本机模型重新编排」才发请求。目标固定为 `http://127.0.0.1:<端口>/v1/chat/completions`。发送的 `messages` 包含[系统提示模板](../talent/agent.py)和选定岗位的要求名称、类别、编号、证据状态与对应引文。请自行确保所用本机模型服务不向外传输材料。

响应的 `choices[0].message.content` 应为以下结构的 JSON 字符串。

```json
{"order":["E2","E1","E3"],"angles":{"E1":"ownership","E2":"check","E3":"task"}}
```

每项必须出现一次，角度仅允许具体任务、独立范围或结果验证。最终措辞由服务端依据原文、复核结果和固定问句生成。未提及项使用开放式问题。输出缺项、编号错误、网络异常或格式不合法时切回规则，并显示来源。模型调用不更改证据或复核。测试使用本机模拟响应，未内置模型权重。
