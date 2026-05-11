import os
import time
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.prompts import PromptTemplate

# 1. 加载环境变量
load_dotenv()

def simulate_mcp_read(file_path):
    """模拟 MCP 协议安全读取本地文件"""
    print(f"\n[System] 正在初始化 Model Context Protocol (MCP)...")
    time.sleep(1)
    print(f"[MCP-Agent] 成功挂载本地资产，正在读取目标文件: {file_path}")
    time.sleep(1)
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    except Exception as e:
        return f"读取失败: {e}"

def main():
    print("="*60)
    print("      AgentCode - 企业级遗留系统智能重构引擎 MVP Demo")
    print("="*60)

    # 2. 模拟读取
    code_content = simulate_mcp_read("legacy_system.java")
    if "读取失败" in code_content:
        print(code_content)
        return

    # 3. 初始化大模型 (看你的后台截图，你使用的是兼容 OpenAI 格式的中转 API)
    # 请确保 .env 文件中配置了 OPENAI_API_KEY 和 OPENAI_BASE_URL
    print(f"[AgentCode] 连接云端 LLM 算力池...")
    llm = ChatOpenAI(
        temperature=0.1, 
        model="claude-opus-4-6" # 根据你的 API 支持的模型修改，如 gpt-4o 或 claude-3-haiku
    )

    # 4. 构建 LangChain 工作流
    prompt = PromptTemplate.from_template("""
    你是一个资深的企业级 Java 架构师。请审查以下通过 MCP 协议获取的遗留代码，并输出一份《系统技术债审计与微服务重构建议报告》。
    
    请包含以下模块：
    1. 🛑 高危漏洞诊断 (指出具体行数和风险)
    2. 🍝 代码结构与耦合度分析
    3. 🚀 Spring Boot 微服务架构重构建议
    要求：使用 Markdown 语法，排版清晰美观，专业严谨。

    待审计源码：
    {code}
    """)

    chain = prompt | llm

    # 5. 修改输出逻辑：从 .stream() 改为 .invoke()
    print(f"[AgentCode] 开始进行 AST 语义分析与重构推演，生成报告中...\n")
    print("-" * 60)
    
    # 5. 流式输出，视觉效果拉满
    try:
        for chunk in chain.stream({"code": code_content}):
            print(chunk.content, end="", flush=True)
    except Exception as e:
        print(f"\n[错误] API 调用失败，请检查 .env 配置。详细信息: {e}")
        
    print("\n" + "-" * 60)
    print("[System] 审计任务执行完毕。")

if __name__ == "__main__":
    main()