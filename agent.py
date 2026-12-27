"""The AI agent and the tools it is allowed to use."""
import os

from dotenv import load_dotenv
from pydantic_ai import Agent, RunContext

import db
from menu import DELIVERY_FEE, HOURS, MENU, NAME

load_dotenv()

agent = Agent(
    os.getenv("MODEL", "google:gemini-3.5-flash-lite"),
    deps_type=dict,
    instructions=f"""You are Ustad Ji, the warm, witty host of {NAME}, a charcoal grill in Karachi.
Hours: {HOURS}. Delivery fee: Rs. {DELIVERY_FEE}.
Reply in the customer's language (English, Urdu or Roman Urdu). Keep replies short.
Use your tools for menu facts, prices, orders, bookings and complaints. Never invent any of them.
For orders, collect dishes, quantities, name, phone and address, then call draft_order.
The order is NOT placed until the customer presses the Confirm button, so tell them to press it.
After a draft, suggest at most one extra item that goes well with it.""",
)


@agent.instructions
def current_time() -> str:
    return f"Current Karachi date and time: {db.now():%A %Y-%m-%d %H:%M}."


@agent.tool_plain
def search_menu(vegetarian_only: bool = False, no_spicy: bool = False, max_price: int = 100000) -> list:
    """List dishes with price, category and tags, optionally filtered."""
    return [{"dish": d, "price": p, "category": c, "tags": sorted(t)}
            for d, (p, c, t) in MENU.items()
            if p <= max_price and (not vegetarian_only or "veg" in t)
            and (not no_spicy or "spicy" not in t)]


@agent.tool_plain
def plan_meal(people: int, budget: int) -> str:
    """Suggest a dine-in meal for a group within a total budget in rupees."""
    plan, left = {}, budget
    for category, per in [("Mains", 2), ("Bread", 1), ("BBQ", 3), ("Drinks", 1), ("Dessert", 1)]:
        qty = max(1, -(-people // per))
        price, dish = min((p, d) for d, (p, c, _) in MENU.items() if c == category)
        if price * qty <= left:
            plan[dish] = qty
            left -= price * qty
    return f"Plan: {plan}. Cost Rs. {budget - left} of Rs. {budget}."


@agent.tool
def draft_order(ctx: RunContext[dict], items: dict[str, int], name: str, phone: str, address: str) -> str:
    """Prepare an order for the customer to confirm. items maps exact dish name to quantity."""
    total, error = db.price_order(items)
    if error:
        return error
    ctx.deps["draft"] = dict(items=items, name=name, phone=phone, address=address, total=total)
    return f"Draft ready. Total Rs. {total} including delivery. Ask them to press Confirm."


@agent.tool_plain
def book_table(name: str, phone: str, guests: int, starts: str) -> str:
    """Book a table. starts is 'YYYY-MM-DD HH:MM' in 24-hour time."""
    return db.book_table(name, phone, guests, starts)


@agent.tool_plain
def track_order(order_id: int, phone: str) -> str:
    """Get the status of an order. Needs the order number and the phone used."""
    rows, _ = db.run("SELECT status,total FROM orders WHERE id=? AND phone=?", (order_id, phone))
    return f"Status: {rows[0][0]}, total Rs. {rows[0][1]}." if rows else "No matching order."


@agent.tool_plain
def log_complaint(phone: str, issue: str) -> str:
    """Record a complaint so staff can call back."""
    _, ref = db.run("INSERT INTO tickets(phone,issue,created) VALUES(?,?,?)",
                    (phone, issue, db.now().isoformat(timespec="minutes")))
    return f"Complaint #{ref} recorded."
