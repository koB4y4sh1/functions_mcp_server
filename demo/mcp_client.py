# Copyright (c) Microsoft. All rights reserved.

import asyncio
import os

from dotenv import load_dotenv

from semantic_kernel.agents import ChatCompletionAgent, ChatHistoryAgentThread
from semantic_kernel.connectors.ai.open_ai import AzureChatCompletion
from semantic_kernel.connectors.mcp import MCPStreamableHttpPlugin

# Set Environment
load_dotenv()

# Simulate a conversation with the agent
USER_INPUTS = [
    # 単純な四則演算（加算 + 乗算の組み合わせで逐次ツール呼び出しを誘導）
    "Please compute (12 + 7) * 3 and show each operation step using the available tools.",
    # 複合式（加・引・掛・割を分解して順番に実行させる）
    "Break down and calculate 120 - 35 + 8 * 4 / 2 using separate tool calls for each arithmetic step.",
    # 応用（平均 = (合計)/個数 で複数のツールチェーンを期待）
    "Find the average of the numbers 15, 23, 9, and 13. Show the sequence of tool calls you use.",
]


async def main():
    # 1. Create the agent
    async with MCPStreamableHttpPlugin(
        name="functions_mcp_server",
        description="Calculator Plugin",
        url=os.getenv("MCP_SERVER_URL"),
        headers={
            "x-functions-key": os.getenv("APPLICATION_KEY"),
            "Authorization": f"Bearer token"
        },
    ) as mcp_plugin:
        agent = ChatCompletionAgent(
            service=AzureChatCompletion(),
            name="CalculatorAgent",
            instructions=(
                "You are a calculation assistant. Use the exposed MCP tools add, subtract, multiply, and divide to "
                "perform arithmetic. Always choose the appropriate tool instead of computing internally so that "
                "operations are traceable. If the user asks multi‑step math, break it into sequential tool calls. "
                "If a request is outside basic numeric calculations, briefly say you only handle arithmetic with these four operations."
            ),
            plugins=[mcp_plugin],
        )

        for user_input in USER_INPUTS:
            # 2. Create a thread to hold the conversation
            # If no thread is provided, a new thread will be
            # created and returned with the initial response
            thread: ChatHistoryAgentThread | None = None

            print(f"# User: {user_input}")
            # 3. Invoke the agent for a response
            response = await agent.get_response(messages=user_input, thread=thread)
            print(f"# {response.name}: {response} ")
            thread = response.thread

            # 4. Cleanup: Clear the thread
            await thread.delete() if thread else None

if __name__ == "__main__":
    asyncio.run(main())