"""Run the LinkedIn outreach SaaS: uvicorn from project root."""

import uvicorn

if __name__ == "__main__":
    port = 8001
    print(
        f"LinkedIn outreach SaaS: http://127.0.0.1:{port}/\n"
        f"  (If localhost fails, use 127.0.0.1)",
        flush=True,
    )
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=port,
        reload=True,
    )
