from fastmcp import FastMCP


mcp=FastMCP("websearchSSE")
# 把add方法用fastmcp的注解方式，封装成mcp，执行main后会把这个mcp服务启动，返回一个链接
@mcp.tool()
def add(a: int, b: int) -> int:
    """Add two numbers"""
    return a + b

if __name__ == '__main__':
    mcp.run(transport='sse')