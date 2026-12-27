"""SQLite storage and business rules. Money and availability are decided here, not by the AI."""
import json
import sqlite3
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from menu import DELIVERY_FEE, MENU, TABLES

STATUSES = ["Received", "Cooking", "Out for delivery", "Delivered", "Cancelled"]


def now():
    return datetime.now(ZoneInfo("Asia/Karachi")).replace(tzinfo=None)


def run(sql, args=()):
    con = sqlite3.connect("restaurant.db")
    try:
        with con:
            cur = con.execute(sql, args)
            return cur.fetchall(), cur.lastrowid
    finally:
        con.close()


run("CREATE TABLE IF NOT EXISTS orders(id INTEGER PRIMARY KEY, name TEXT, phone TEXT,"
    " address TEXT, items TEXT, total INTEGER, status TEXT, created TEXT)")
run("CREATE TABLE IF NOT EXISTS bookings(id INTEGER PRIMARY KEY, name TEXT, phone TEXT,"
    " guests INTEGER, table_no INTEGER, starts TEXT)")
run("CREATE TABLE IF NOT EXISTS tickets(id INTEGER PRIMARY KEY, phone TEXT, issue TEXT, created TEXT)")


def price_order(items):
    """items: {dish: quantity}. Returns (total, error)."""
    if not items:
        return 0, "The order is empty."
    for dish, qty in items.items():
        if dish not in MENU:
            return 0, f"'{dish}' is not on the menu."
        if not 1 <= qty <= 50:
            return 0, "Quantity must be between 1 and 50."
    return sum(MENU[d][0] * q for d, q in items.items()) + DELIVERY_FEE, None


def place_order(draft):
    _, order_id = run(
        "INSERT INTO orders(name,phone,address,items,total,status,created) VALUES(?,?,?,?,?,?,?)",
        (draft["name"], draft["phone"], draft["address"], json.dumps(draft["items"]),
         draft["total"], STATUSES[0], now().isoformat(timespec="minutes")))
    return order_id


def book_table(name, phone, guests, starts):
    """starts: 'YYYY-MM-DD HH:MM'. A booking holds its table for 2 hours."""
    try:
        start = datetime.strptime(starts, "%Y-%m-%d %H:%M")
    except ValueError:
        return "Use the format YYYY-MM-DD HH:MM."
    if start < now():
        return "That time has already passed."
    if not 12 <= start.hour <= 22:
        return "Bookings are from 12:00 to 22:59."
    if guests < 1:
        return "At least one guest is needed."
    rows, _ = run("SELECT table_no, starts FROM bookings")
    busy = {t for t, s in rows if abs(datetime.fromisoformat(s) - start) < timedelta(hours=2)}
    for table, seats in sorted(TABLES.items(), key=lambda x: x[1]):
        if seats >= guests and table not in busy:
            _, ref = run("INSERT INTO bookings(name,phone,guests,table_no,starts) VALUES(?,?,?,?,?)",
                         (name, phone, guests, table, start.isoformat()))
            return f"Booked table {table} for {guests} on {starts}. Booking #{ref}."
    return "No suitable table is free then. Suggest another time."
