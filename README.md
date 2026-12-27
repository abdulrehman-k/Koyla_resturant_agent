# Koyla House AI Agent
A restaurant agent that takes actions with tools, not just a chatbot.

## Features
- Orders priced by Python and placed only after the customer presses Confirm
- Table booking with clash detection
- Budget meal planner, vegetarian and non-spicy filters
- Order tracking and complaint tickets
- Staff dashboard: order status, sales, bookings, complaints
- English, Urdu and Roman Urdu

## Run
1. `pip install -r requirements.txt`
2. Copy `.env.example` to `.env` and add your Gemini API key
3. `streamlit run app.py`

## Demo script
1. "4 log hain, budget 3000, kya khayen?"
2. "2 chicken biryani aur 2 garlic naan deliver kar do"
3. "Book a table for 6 tomorrow at 8 pm"
4. Open Kitchen (PIN 1234) and change the order status, then ask the agent to track it.

## Limits
Demo project: a shared staff PIN and a local SQLite file are not enough for real customers.
