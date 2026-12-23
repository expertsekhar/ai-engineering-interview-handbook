from mcp.server.fastmcp import FastMCP
from typing_extensions import TypedDict

app = FastMCP("inventory-demo")
PRODUCTS = {"P1": ("Notebook", 12),
            "P2": ("Pencil", 40)}

class StockResult(TypedDict):
    sku: str
    title: str
    count: int

@app.tool()
def stock(sku: str) -> StockResult:
    """Read the current stock for a known demo SKU."""
    if sku not in PRODUCTS:
        raise ValueError("Item unavailable")
    title, count = PRODUCTS[sku]
    return {"sku": sku, "title": title, "count": count}

@app.resource("inventory://policy")
def policy() -> str:
    return "Stock is illustrative; no reservations are made."

@app.prompt()
def stock_summary(sku: str) -> str:
    return (f"Read stock for {sku}. Summarize verified "
            "quantity; do not promise availability.")

if __name__ == "__main__":
    app.run(transport="stdio")
