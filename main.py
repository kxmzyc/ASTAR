import json
import os
import re
import time

from dotenv import load_dotenv
from langchain_core.prompts import PromptTemplate
from langchain_openai import ChatOpenAI
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.syntax import Syntax
from rich.table import Table

from ast_engine import find_sensitive_strings, mask_source

load_dotenv()

console = Console()

JAVA_FILE = "legacy_system.java"
OUTPUT_DIR = "AgentCode_Output"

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


def simulate_mcp_read(file_path):
    import tree_sitter_java as tsjava
    from tree_sitter import Language, Parser

    with Progress(
        SpinnerColumn("dots"),
        TextColumn("[bold cyan]{task.description}"),
        console=console,
        transient=True,
    ) as progress:
        task = progress.add_task("正在初始化 Model Context Protocol (MCP)...", total=None)
        time.sleep(0.8)

        progress.update(task, description=f"MCP-Agent 挂载本地资产，读取: {file_path}")
        with open(file_path, "rb") as f:
            source = f.read()
        time.sleep(0.5)

        progress.update(task, description="tree-sitter 构建 AST 语法树...")
        java_lang = Language(tsjava.language())
        parser = Parser(java_lang)
        tree = parser.parse(source)
        time.sleep(0.5)

        progress.update(task, description="AST 节点扫描：检索敏感字符串字面量...")
        sensitive_positions = []
        find_sensitive_strings(tree.root_node, sensitive_positions)
        time.sleep(0.4)

        progress.update(task, description="执行脱敏替换，生成安全上下文...")
        masked_code = mask_source(source, sensitive_positions)
        time.sleep(0.3)

    console.print(
        f"  [bold yellow][AST Gateway][/bold yellow] 扫描完成，发现 "
        f"[bold red]{len(sensitive_positions)}[/bold red] 处敏感字面量，已全部脱敏"
    )
    return masked_code


def parse_llm_json(text):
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


def write_output_files(data):
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    report_path = os.path.join(OUTPUT_DIR, "audit_report.md")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("# AgentCode 技术债审计报告\n\n")
        f.write(data["reports"])

    written = ["audit_report.md"]
    for file_info in data.get("files", []):
        filename = file_info["filename"]
        filepath = os.path.join(OUTPUT_DIR, filename)
        sub_dir = os.path.dirname(filepath)
        if sub_dir:
            os.makedirs(sub_dir, exist_ok=True)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(file_info["content"])
        written.append(filename)
    return written


def main():
    console.print(
        Panel(
            "[bold white]AgentCode — 企业级遗留系统智能重构引擎 MVP[/bold white]\n"
            "[dim]AST Security Gateway · LLM Reasoning · Microservice Scaffolding[/dim]",
            border_style="bright_blue",
            padding=(1, 4),
        )
    )

    # ── Phase 1: AST 脱敏 ──
    console.rule("[bold cyan]Phase 1 · AST 安全脱敏网关", style="cyan")
    try:
        masked_code = simulate_mcp_read(JAVA_FILE)
    except FileNotFoundError:
        console.print(f"[bold red][错误] 文件 {JAVA_FILE} 不存在[/bold red]")
        return
    except Exception as e:
        console.print(f"[bold red][错误] AST 解析失败: {e}[/bold red]")
        return

    console.print("\n[dim]─── 脱敏后源码预览 ───[/dim]")
    console.print(Syntax(masked_code, "java", theme="monokai", line_numbers=True))
    console.print("[dim]─── 预览结束 ───[/dim]\n")

    # ── Phase 2: LLM 推演 ──
    console.rule("[bold cyan]Phase 2 · LLM 重构推演", style="cyan")

    llm = ChatOpenAI(
        temperature=0.1,
        model=os.getenv("MODEL_NAME", "claude-opus-4-6"),
    )
    chain = PromptTemplate.from_template(PROMPT_TEMPLATE) | llm

    full_response = ""
    with Progress(
        SpinnerColumn("dots"),
        TextColumn("[bold cyan]{task.description}"),
        console=console,
        transient=True,
    ) as progress:
        task = progress.add_task("连接云端 LLM 算力池...", total=None)
        time.sleep(0.5)
        progress.update(task, description="流式接收重构推演结果...")

        try:
            for chunk in chain.stream({"code": masked_code}):
                full_response += chunk.content
                progress.update(
                    task,
                    description=f"流式接收中... ({len(full_response)} chars)",
                )
        except Exception as e:
            console.print(f"\n[bold red][错误] API 调用失败: {e}[/bold red]")
            return

    console.print(f"  [bold green][LLM][/bold green] 推演完成，共接收 {len(full_response)} 字符")

    # ── Phase 3: JSON 解析 + 文件落地 ──
    console.rule("[bold cyan]Phase 3 · 物理文件落地", style="cyan")

    try:
        data = parse_llm_json(full_response)
    except (json.JSONDecodeError, ValueError) as e:
        console.print(f"[bold red][错误] JSON 解析失败: {e}[/bold red]")
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        fallback = os.path.join(OUTPUT_DIR, "raw_response.txt")
        readable = full_response.replace("\\n", "\n").replace("\\t", "\t")
        with open(fallback, "w", encoding="utf-8") as f:
            f.write(readable)
        console.print(f"[bold yellow][Fallback] 原始响应已保存至 {fallback}[/bold yellow]")
        return

    console.print(
        "[bold magenta][AgentCode] 推演成功，正在物理还原微服务架构...[/bold magenta]"
    )

    written = []
    with Progress(
        SpinnerColumn("dots"),
        TextColumn("[bold green]{task.description}"),
        console=console,
        transient=True,
    ) as progress:
        task = progress.add_task("写入文件...", total=None)
        try:
            written = write_output_files(data)
        except Exception as e:
            console.print(f"[bold red][错误] 文件写入失败: {e}[/bold red]")
            return
        time.sleep(0.3)

    for name in written:
        console.print(f"  [bold green][+] 成功生成组件：{name}[/bold green]")

    # ── 汇总 ──
    console.print()
    table = Table(title="产物清单", border_style="bright_blue", show_lines=True)
    table.add_column("文件名", style="cyan")
    table.add_column("路径", style="dim")
    for name in written:
        table.add_row(name, os.path.join(OUTPUT_DIR, name))
    console.print(table)

    console.print(
        Panel(
            f"[bold bright_green]全部产物已输出至 ./{OUTPUT_DIR}/\n"
            "审计重构流水线执行完毕[/bold bright_green]",
            border_style="green",
        )
    )


if __name__ == "__main__":
    main()
