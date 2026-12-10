# DeepProf

## 你的学科导师，和人工智能导师把问题聊透

DeepProf 陪你从具体困惑出发，在连续追问中理清思路，逐步建立自己的知识路径。

它不是一次性的问答工具，而是一位可以持续交流的学科导师。你可以选择一个与你当前问题贴近的导师，从课程概念、作业、实验、论文、考试或学习规划中的真实问题开始，把“没想明白”的地方一点点聊清楚。

## 为什么是 DeepProf

### 从专业出发

DeepProf 提供专业导师，覆盖哲学、经济学、法学、教育学、文学、历史学、理学、工学、农学、医学、管理学和艺术学。导师会围绕专业知识、能力训练和实践路径展开交流，让提问更贴近真实学习场景。

### 按你的节奏追问

你可以随时补充背景、提出反例、要求换一种解释，或者继续追问一个细节。导师会结合上下文继续深入，而不是每次都从零开始回答。

### 把理解留下

一次对话不只用于得到结论，也可以成为学习线索。DeepProf 更关注你如何形成判断、如何拆解问题，以及如何把方法迁移到下一门课程或下一个项目。

## 核心体验

- **选择导师**：按学科、专业类、专业方向或交流风格找到适合的导师。
- **连续对话**：围绕同一个问题持续追问，让理解逐步深入。
- **流式输出**：回复会边生成边显示，不需要等待完整结果。
- **性能指标**：每条回复完成后显示 TTFT、字符吞吐量和输出字符数。
- **模型设置**：支持 OpenAI、DeepSeek 和兼容 OpenAI 接口的自定义服务。
- **连接测试**：保存配置前可以直接测试 API 地址、模型和密钥是否可用。
- **本地记忆**：开启“记住配置”后，模型配置会保存在当前浏览器。

## 一次学习如何发生

1. 从当前真正卡住的问题开始。
2. 选择与你问题匹配的学科导师。
3. 描述目标、材料、课程背景或具体困难。
4. 在连续追问中检查假设、补充证据、调整思路。
5. 把结论转化为可执行的练习、阅读或实践步骤。

## 快速开始

### 环境要求

- Python 3.14+
- `uv`
- Node.js 22.18+ 或 24.12+
- npm

### 启动后端

```bash
uv sync
uv run uvicorn app.main:app --reload --port 8080
```

后端启动后可访问：

- API：`http://127.0.0.1:8080/api`
- 接口文档：`http://127.0.0.1:8080/docs`

### 启动前端

```bash
cd ui
npm install
npm run dev
```

开发环境由 Vite 将 `/api` 代理到 `http://127.0.0.1:8080`。

## 配置模型服务

可以在前端“系统设置”中填写服务商、API 地址、模型名称和 API Key，并点击“测试连接”验证配置。

也可以使用服务端环境变量：

```bash
export OPENAI_API_KEY="sk-..."
export OPENAI_MODEL="gpt-4.1-mini"
export OPENAI_BASE_URL="https://api.openai.com/v1"
```

支持的环境变量：

| 变量 | 用途 |
| --- | --- |
| `OPENAI_API_KEY` | 服务端模型密钥 |
| `OPENAI_BASE_URL` | 兼容 OpenAI 的 API 地址 |
| `OPENAI_MODEL` | 默认模型名称 |
| `DEEPPROF_OPENAI_API_KEY` | DeepProf 专用密钥变量 |
| `DEEPPROF_DB_PATH` | SQLite 数据文件路径 |
| `DEEPPROF_CORS_ORIGINS` | 允许访问 API 的前端来源 |

前端填写的密钥只随请求转发，不会写入后端数据库。开启“记住配置”后，配置会保存在当前浏览器的 `localStorage`。

## 项目结构

```text
app/
├── main.py
├── api/
│   ├── dependencies.py
│   ├── router.py
│   └── routes/
├── core/
├── db/
├── domain/
├── schemas/
└── services/
data/
└── deepprof.sqlite3
ui/
├── src/
│   ├── components/
│   ├── data/
│   └── views/
└── vite.config.ts
```

- `app/api`：FastAPI 路由与依赖注入。
- `app/schemas`：请求和响应数据结构。
- `app/services`：导师、对话和模型连接服务。
- `app/db`：SQLite 访问层。
- `data/deepprof.sqlite3`：导师与专业知识数据。
- `ui/src`：Vue 3 前端。

## 主要接口

| 方法 | 路径 | 用途 |
| --- | --- | --- |
| `GET` | `/api/health` | 服务健康状态 |
| `GET` | `/api/mentors` | 导师目录 |
| `GET` | `/api/mentors/stats` | 导师与学科统计 |
| `GET` | `/api/mentors/disciplines` | 学科与专业类结构 |
| `GET` | `/api/mentors/{id}` | 导师详情 |
| `POST` | `/api/mentors/generate` | 自定义导师名称与交流风格 |
| `POST` | `/api/chat` | 非流式对话 |
| `POST` | `/api/chat/stream` | NDJSON 流式对话与性能指标 |
| `POST` | `/api/models/test` | 测试模型服务连接 |

流式接口返回的事件包括：

- `start`：开始生成。
- `delta`：增量文本。
- `done`：生成完成，并包含 `ttftMs`、`charsPerSecond` 和 `outputChars`。
- `error`：连接或生成错误。

## 测试与构建

```bash
uv run python -m unittest discover -s tests -v
```

```bash
cd ui
npm run build
```

## 数据与隐私

- 导师目录和专业知识保存在本地 SQLite 中。
- 应用运行时只读取数据库，不依赖外部文档。
- 对话密钥不会写入后端数据库。
- 浏览器“记住配置”使用 `localStorage`，请勿在公共设备上保存密钥。
- 对话回复仍可能需要人工核查，重要信息请结合课程材料和专业意见确认。
