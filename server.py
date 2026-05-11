import json
import os
import re

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from langchain_core.prompts import PromptTemplate
from langchain_openai import ChatOpenAI
from pydantic import BaseModel
from sse_starlette.sse import EventSourceResponse

from ast_engine import parse_and_mask

load_dotenv()

app = FastAPI(
    title="AgentCode API",
    description="企业级遗留系统智能重构引擎 — Web Service",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

PROMPT_TEMPLATE = """\
你是一位资深企业级 Java 架构师。下面是一份经过 AST 安全网关脱敏处理的遗留系统源码。
所有敏感信息（密码、数据库连接串等）已被替换为 <MASKED_SECRET>，这是安全合规要求，请勿尝试还原。

请对这份代码进行完整的技术债审计与 Spring Boot 微服务重构。

你**必须且仅**输出一个合法的 JSON 字符串，严禁包含 Markdown 代码块标记（```json 等）或任何自然语言解释。
JSON 结构如下：
{{"reports": "审计摘要（包含高危漏洞诊断、耦合度分析、重构策略）", "files": [{{"filename": "文件名", "content": "完整代码内容"}}]}}

files 数组中请至少包含以下重构产物：
- UserController.java （REST 控制器）
- UserService.java （业务逻辑层）
- UserRepository.java （数据访问层）
- application.yml （Spring Boot 配置，敏感字段用占位符 ${{DB_PASSWORD}} 等）

【强烈注意 - JSON 转义规范】
由于生成的代码将被放入 JSON 的 content 字符串值中，你必须严格遵守以下规则，否则 JSON 将无法解析：
1. 代码中所有的双引号 " 必须严格转义为 \\"
2. 代码的换行必须用 \\n 字符表示，严禁在 JSON 字符串内部出现真实的换行符
3. 反斜杠 \\ 本身必须转义为 \\\\
4. 最终输出必须是单行合法 JSON，可以直接被 json.loads() 解析

待审计脱敏源码：
{code}
"""


class ScanRequest(BaseModel):
    source_code: str


class RefactorRequest(BaseModel):
    masked_code: str
    stream: bool = True


def parse_llm_json(text: str) -> dict:
    text = text.strip()
    if text.startswith("```"):
        text = text[text.index("\n") + 1 :]
    if text.endswith("```"):
        text = text[: text.rfind("```")]
    text = text.strip()

    match = re.search(r"\{.*\}", text, re.DOTALL)
    if not match:
        raise ValueError("响应中未找到 JSON 对象")
    json_str = match.group(0)

    try:
        return json.loads(json_str)
    except json.JSONDecodeError:
        pass

    fixed = re.sub(
        r'("content"\s*:\s*")(.*?)("(?:\s*[,\}]))',
        lambda m: m.group(1) + m.group(2).replace("\n", "\\n") + m.group(3),
        json_str,
        flags=re.DOTALL,
    )
    return json.loads(fixed)


def get_llm():
    return ChatOpenAI(
        temperature=0.1,
        model=os.getenv("MODEL_NAME", "claude-opus-4-6"),
    )


# ──────────────────────────────────────────────
#  POST /api/v1/scan — AST 安全扫描 + 脱敏
# ──────────────────────────────────────────────
@app.post("/api/v1/scan")
async def scan(req: ScanRequest):
    if not req.source_code.strip():
        raise HTTPException(status_code=400, detail="source_code 不能为空")
    try:
        result = parse_and_mask(req.source_code)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AST 解析失败: {e}")
    return result


# ──────────────────────────────────────────────
#  POST /api/v1/refactor — LLM 重构推演
#  stream=true  → SSE 流式输出 (默认)
#  stream=false → 同步返回完整 JSON
# ──────────────────────────────────────────────
@app.post("/api/v1/refactor")
async def refactor(req: RefactorRequest):
    if not req.masked_code.strip():
        raise HTTPException(status_code=400, detail="masked_code 不能为空")

    chain = PromptTemplate.from_template(PROMPT_TEMPLATE) | get_llm()

    if req.stream:
        return EventSourceResponse(
            _stream_refactor(chain, req.masked_code),
            media_type="text/event-stream",
        )

    full_response = ""
    try:
        for chunk in chain.stream({"code": req.masked_code}):
            full_response += chunk.content
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"LLM 调用失败: {e}")

    try:
        data = parse_llm_json(full_response)
    except (json.JSONDecodeError, ValueError) as e:
        raise HTTPException(
            status_code=502,
            detail={"error": f"JSON 解析失败: {e}", "raw": full_response},
        )

    return data


async def _stream_refactor(chain, masked_code: str):
    full_response = ""
    try:
        for chunk in chain.stream({"code": masked_code}):
            token = chunk.content
            full_response += token
            yield {"event": "token", "data": token}
    except Exception as e:
        yield {"event": "error", "data": str(e)}
        return

    try:
        data = parse_llm_json(full_response)
        yield {"event": "result", "data": json.dumps(data, ensure_ascii=False)}
    except (json.JSONDecodeError, ValueError) as e:
        yield {
            "event": "parse_error",
            "data": json.dumps(
                {"error": str(e), "raw": full_response}, ensure_ascii=False
            ),
        }

    yield {"event": "done", "data": ""}


# ──────────────────────────────────────────────
#  Health check
# ──────────────────────────────────────────────
@app.get("/health")
async def health():
    return {"status": "ok", "service": "AgentCode API"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
