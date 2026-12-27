
import os
from contextvars import ContextVar

import httpx
from mcp.server.fastmcp import FastMCP
from mcp.server.transport_security import TransportSecuritySettings

from app.security import verify_access_token


API_URL = os.getenv(
    "TWIGGY_API_URL",
    "http://127.0.0.1:8000"
)

current_access_token = ContextVar(
    "current_access_token",
    default=None
)

mcp = FastMCP(
    "Twiggy Genie",
    stateless_http=True,
    transport_security=TransportSecuritySettings(
        allowed_hosts=[
            "twiggy-genie-mcp-d7os.onrender.com",
            "twiggy-genie-mcp-d7os.onrender.com:*"
        ],
        allowed_origins=[
            "http://localhost:*",
            "http://127.0.0.1:*",
            "https://twiggy-genie-frontend-mj1v.onrender.com"
        ]
    )
)


class MCPAuthMiddleware:
    """Authenticate every MCP request using the user's JWT."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        headers = dict(scope.get("headers", []))
        authorization = headers.get(
            b"authorization", b""
        ).decode()

        if not authorization.startswith("Bearer "):
            await self.unauthorized(send)
            return

        token = authorization.split(" ", 1)[1].strip()

        if verify_access_token(token) is None:
            await self.unauthorized(send)
            return

        token_context = current_access_token.set(token)

        try:
            await self.app(scope, receive, send)
        finally:
            current_access_token.reset(token_context)

    async def unauthorized(self, send):
        import json

        body = json.dumps({
            "detail": "Invalid or missing authentication token"
        }).encode()

        await send({
            "type": "http.response.start",
            "status": 401,
            "headers": [
                (b"content-type", b"application/json"),
                (b"content-length", str(len(body)).encode())
            ]
        })

        await send({
            "type": "http.response.body",
            "body": body
        })


async def api_request(method, endpoint, **kwargs):
    token = current_access_token.get()

    if not token:
        return {"error": "Authentication required"}

    headers = {
        "Authorization": f"Bearer {token}"
    }

    try:
        async with httpx.AsyncClient(
            base_url=API_URL,
            timeout=30
        ) as client:
            response = await client.request(
                method,
                endpoint,
                headers=headers,
                **kwargs
            )

        try:
            data = response.json()
        except ValueError:
            data = {"message": response.text}

        if response.is_error:
            return {
                "error": data,
                "status_code": response.status_code
            }

        return data

    except httpx.RequestError:
        return {
            "error": "Commerce API is unavailable."
        }


# TOOL 1: Search restaurants
@mcp.tool()
async def search_restaurants(
    city: str = "",
    cuisine: str = "",
    min_rating: float = 0
) -> dict:
    """Search restaurants by city, cuisine and minimum rating."""

    params = {}

    if city:
        params["city"] = city

    if cuisine:
        params["cuisine"] = cuisine

    if min_rating > 0:
        params["min_rating"] = min_rating

    return await api_request(
        "GET",
        "/restaurants/",
        params=params
    )


# TOOL 2: Get restaurant menu
@mcp.tool()
async def get_menu(restaurant_id: str) -> dict:
    """Get all dishes available at a restaurant."""

    return await api_request(
        "GET",
        f"/menu/{restaurant_id}"
    )


# TOOL 3: Add dish to cart
@mcp.tool()
async def add_to_cart(
    dish_id: str,
    quantity: int = 1
) -> dict:
    """Add a dish to the authenticated user's cart."""

    if quantity < 1 or quantity > 20:
        return {"error": "Quantity must be between 1 and 20"}

    return await api_request(
        "POST",
        "/cart/add",
        json={
            "dish_id": dish_id,
            "quantity": quantity
        }
    )


# TOOL 4: View cart
@mcp.tool()
async def view_cart() -> dict:
    """View the authenticated user's shopping cart."""

    return await api_request(
        "GET",
        "/cart/"
    )


# TOOL 5: Preview order
@mcp.tool()
async def preview_order() -> dict:
    """Preview the cart and generate an order confirmation ID."""

    return await api_request(
        "POST",
        "/orders/preview"
    )


# TOOL 6: Place order
@mcp.tool()
async def place_order(confirmation_id: str) -> dict:
    """Place an order using a valid confirmation ID from preview_order."""

    if not confirmation_id:
        return {"error": "Confirmation ID is required"}

    return await api_request(
        "POST",
        "/orders/place",
        json={
            "confirmation_id": confirmation_id
        }
    )


# TOOL 7: Track order
@mcp.tool()
async def track_order(order_id: int) -> dict:
    """Track the status of an order belonging to the authenticated user."""

    return await api_request(
        "GET",
        f"/orders/track/{order_id}"
    )


# TOOL 8: Cancel order
@mcp.tool()
async def cancel_order(order_id: int) -> dict:
    """Cancel an eligible order belonging to the authenticated user."""

    return await api_request(
        "POST",
        f"/orders/cancel/{order_id}"
    )


# Expose the MCP Streamable HTTP endpoint
mcp_app = mcp.streamable_http_app()

app = MCPAuthMiddleware(mcp_app)
