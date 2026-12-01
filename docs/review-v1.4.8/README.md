# 模型连接：预设与自定义（v1.4.8）审核

> 2026-12-01｜HTML 交互预览。下面均为 **HTML 浏览器截图**（Edge 158 无头模式，390 × 844 视口，2 倍像素），不是 Android 截图；真实文本模型调用尚未接入。

## 本轮改动

「设置 → AI 模型路由」的新增 / 编辑模型连接改为两段式，参考 Ekko Studio 的「添加 Provider」：

- **预设**：选择 Provider、填写 API Key，默认模型从自动获取的列表里选择；Base URL 随预设带出，不可修改。内置 27 个 Provider，清单与 Android 实现一致。
- **自定义**：名称（留空按 Base URL 生成）、Base URL（仅 HTTPS）、API Key、默认模型、上下文长度（可选，步进 ±1000）和 API 模式（chat_completions / responses / anthropic_messages）。
- **默认模型是可输入的选择框**：模型列表自动向所填地址获取，只发送 API Key；候选列表在输入框下方，输入时按输入内容过滤，选中后保留当前过滤结果；不获取列表也可以直接手填模型 ID。
- 获取失败时显示原因（未填 Key 的 401、跨域、超时等），手填入口保留，不阻塞保存。

## 截图与点击验收

按编号顺序操作，每一步的结果见 [results.json](results.json)。OpenRouter 的公开列表在截图时为 472 个模型（随服务方目录变化）；原型最多列出 500 个候选，其余靠输入过滤。

| 编号 | 页面 / 操作 | 截图 | 本屏验收清单 |
| --- | --- | --- | --- |
| 01 | 设置 → AI 模型路由 → ＋ 新增 | [01-preset-empty.png](01-preset-empty.png) | 默认停在「预设」；Provider 未选、地址为空；提示“选择 Provider 后自动获取可用模型” |
| 02 | 选择 OpenRouter | [02-preset-discovered.png](02-preset-discovered.png) | 地址随预设带出且不可改；自动获取 472 个模型；默认模型填入列表首项并高亮；候选列表可滚动 |
| 03 | 在默认模型里输入 claude | [03-preset-filter.png](03-preset-filter.png) | 候选按输入过滤为 35 个；点选后填入输入框，列表保持过滤结果 |
| 04 | 切到「自定义」，地址填 `https://api.siliconflow.cn/v1` | [04-custom.png](04-custom.png) / [下半部分](05-custom-bottom.png) | 名称自动生成“Api.siliconflow.cn”；未填 Key 时提示“服务返回 401”，模型 ID 仍可手填；上下文长度 − / + 每次 1000；API 模式下拉 |
| 05 | 保存两条连接后的模型路由页 | [06-routes-list.png](06-routes-list.png) | 预设与自定义连接各一行，可编辑、删除；下方各功能的主 / 备模型下拉里出现这两条 |
| 06 | 点“编辑”打开预设连接 | [07-edit-preset.png](07-edit-preset.png) | 回到预设态，重新获取列表并滚动到当前模型；密钥留空提示保留已保存的密钥 |

- [x] **预设**：切换 Provider 后地址随之更新，模型 ID 清空并重新获取列表。
- [x] **自定义**：名称留空时按 Base URL 自动生成；上下文长度（2000）与 API 模式（responses）写入保存结果。
- [x] **获取失败**：提示原因并保留手填入口，不阻塞保存（手填的模型 ID 已保存）。
- [x] **密钥**：原型不保存 API Key（保存结果里没有密钥字段）；正式应用使用本机密钥库。

## 验证范围

截图由 DevTools 协议驱动真实界面元素得到（点击 `[data-action]`、输入事件、从 localStorage 读保存结果），未调用页面内部函数。`tests/preview_v14.py`（Playwright）在本机环境未能运行，未纳入本轮。

Android 端的模型获取、界面与数据安全在 Earthonline 仓库另行做设备验证；两边的预设清单、字段和保存结构保持一致。
