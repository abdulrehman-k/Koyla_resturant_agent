import json
import os

import streamlit as st

import db
from agent import agent
from menu import MENU, NAME

st.set_page_config(page_title=NAME, page_icon="🔥")
state = st.session_state
state.setdefault("chat", [])
state.setdefault("history", [])
state.setdefault("deps", {})

page = st.sidebar.radio("Go to", ["Talk to Ustad Ji", "Menu", "Kitchen (staff)"])
st.title(f"🔥 {NAME}")


def chat_page():
    for role, text in state.chat:
        st.chat_message(role).write(text)

    question = st.chat_input("Order, book a table, or ask for a meal under your budget")
    if question:
        st.chat_message("user").write(question)
        try:
            with st.spinner("Ustad Ji is checking..."):
                result = agent.run_sync(question, message_history=state.history, deps=state.deps)
        except Exception as error:
            st.error(f"Could not reach the AI. Check your API key and try again. ({error})")
            return
        state.history = result.all_messages()
        state.chat += [("user", question), ("assistant", result.output)]
        st.rerun()

    draft = state.deps.get("draft")
    if draft:
        with st.container(border=True):
            st.subheader("Your order")
            for dish, qty in draft["items"].items():
                st.write(f"{qty} × {dish}: Rs. {MENU[dish][0] * qty}")
            st.write(f"**Total with delivery: Rs. {draft['total']}**")
            st.caption(f"{draft['name']}, {draft['phone']}, {draft['address']}")
            yes, no = st.columns(2)
            if yes.button("Confirm order", type="primary"):
                order_id = db.place_order(state.deps.pop("draft"))
                state.chat.append(("assistant", f"Order #{order_id} is confirmed. Shukriya!"))
                st.rerun()
            if no.button("Discard"):
                del state.deps["draft"]
                st.rerun()


def menu_page():
    for category in dict.fromkeys(c for _, c, _ in MENU.values()):
        st.subheader(category)
        for dish, (price, c, tags) in MENU.items():
            if c == category:
                icons = ("🌶️" if "spicy" in tags else "") + ("🌿" if "veg" in tags else "")
                st.write(f"{dish} {icons}: Rs. {price}")


def kitchen_page():
    pin = st.text_input("Staff PIN", type="password")
    if pin != os.getenv("STAFF_PIN", "1234"):
        st.info("Enter the staff PIN to see orders.")
        return
    orders, _ = db.run("SELECT id,name,phone,address,items,total,status,created FROM orders ORDER BY id DESC")
    sales = sum(o[5] for o in orders if o[6] != "Cancelled")
    a, b = st.columns(2)
    a.metric("Orders", len(orders))
    b.metric("Sales incl. delivery", f"Rs. {sales:,}")
    for oid, name, phone, address, items, total, status, created in orders:
        with st.expander(f"#{oid} {name}, Rs. {total}, {status}"):
            st.write(json.loads(items))
            st.write(f"{phone}, {address}, {created}")
            new = st.selectbox("Status", db.STATUSES, db.STATUSES.index(status), key=f"s{oid}")
            if new != status:
                db.run("UPDATE orders SET status=? WHERE id=?", (new, oid))
                st.rerun()
    for title, sql, columns in [
        ("Table bookings", "SELECT id,name,phone,guests,table_no,starts FROM bookings ORDER BY starts",
         ["#", "Name", "Phone", "Guests", "Table", "Time"]),
        ("Complaints", "SELECT id,phone,issue,created FROM tickets ORDER BY id DESC",
         ["#", "Phone", "Issue", "Received"]),
    ]:
        st.subheader(title)
        rows, _ = db.run(sql)
        if rows:
            st.dataframe([dict(zip(columns, r)) for r in rows], hide_index=True)
        else:
            st.caption("Nothing yet.")


{"Talk to Ustad Ji": chat_page, "Menu": menu_page, "Kitchen (staff)": kitchen_page}[page]()
