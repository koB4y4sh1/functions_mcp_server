import sys
import os

from contextvars import ContextVar
from typing import Dict, Optional
from starlette.requests import Request

from fastmcp.server import FastMCP
from fastmcp.server.dependencies import get_http_request
from fastmcp.server.dependencies import get_http_headers


# FUNCTIONS_CUSTOMHANDLER_PORTはFunctions ランタイムが自動設定するため、基本設定不要
mcp_port = int(os.environ.get("FUNCTIONS_CUSTOMHANDLER_PORT", 8080))
mcp = FastMCP("calculator", stateless_http=True, port=mcp_port)

# Optional debug attach (set ENABLE_DEBUGPY=1 to activate)
if os.getenv("ENABLE_DEBUGPY") == "1":
    try:
        import debugpy
        debug_port = int(os.getenv("DEBUGPY_PORT", "5678"))
        # 既に listen 済みでなければ開始
        if not debugpy.is_client_connected():
            debugpy.listen(("0.0.0.0", debug_port))
            print(f"[debug] debugpy listening on {debug_port}")
    except ImportError:
        print("[debug] debugpy not installed (skipping)")
    except Exception as dbg_e:
        print(f"[debug] debugpy init failed: {dbg_e}")


request_headers: ContextVar[Dict[str, str]] = ContextVar("request_headers", default={})


@mcp.tool()
def add(a: float, b: float) -> float:
    """2つの数を足し算します

    Args:
        a: 最初の数
        b: 2番目の数

    Returns:
        足し算の結果
    """
    # 例: 認可キーを参照したい場合 (使わないなら削除可)
    request = get_http_request()
    print("request:", request)
    headers = get_http_headers().get("authorization",None)
    print("headers:", headers)
    return a + b

@mcp.tool()
def subtract(a: float, b: float) -> float:
    """2つの数を引き算します

    Args:
        a: 最初の数（被減数）
        b: 2番目の数（減数）

    Returns:
        引き算の結果
    """
    return a - b

@mcp.tool()
def multiply(a: float, b: float) -> float:
    """2つの数を掛け算します

    Args:
        a: 最初の数
        b: 2番目の数

    Returns:
        掛け算の結果
    """
    return a * b

@mcp.tool()
def divide(a: float, b: float) -> float:
    """2つの数を割り算します

    Args:
        a: 最初の数（被除数）
        b: 2番目の数（除数）

    Returns:
        割り算の結果

    Raises:
        ValueError: bが0の場合
    """
    if b == 0:
        raise ValueError("0で割ることはできません")
    return a / b

if __name__ == "__main__":
    try:
        print("Calculator MCP Server を開始しています...")
        # streamable-http を使うと Uvicorn 上で HTTP サーバーが立ち上がります
        mcp.run(transport="streamable-http")
    except Exception as e:
        print(f"エラーが発生しました: {e}", file=sys.stderr)
        sys.exit(1)
