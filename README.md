# Koyla House AI Agent
A restaurant agent that takes actions with tools, not just a chatbot.

## Features
- Orders priced by Python and placed only after the customer presses Confirm
- Table booking with clash detection
- Budget meal planner, vegetarian and non-spicy filters
- Order tracking and complaint tickets
- Staff dashboard: order status, sales, bookings, complaints
- English, Urdu and Roman Urdu

## Setup
You need Python 3.10 or newer and a Gemini API key from Google AI Studio.

1. Install the packages:
   ```
   python -m pip install -r requirements.txt
   ```
2. Create the `.env` file (Windows: `copy .env.example .env`, macOS/Linux: `cp .env.example .env`).
3. Open `.env` and add your key:
   ```
   GOOGLE_API_KEY=your-key-here
   STAFF_PIN=1234
   ```
4. Start the app:
   ```
   python -m streamlit run app.py
   ```

On Windows, if `python` is not recognized, use `py` instead.

## Project files
| File | Purpose |
|---|---|
| `app.py` | Streamlit screens: chat, menu, kitchen |
| `agent.py` | AI agent and its tools |
| `db.py` | Database, order pricing and booking rules |
| `menu.py` | Restaurant name, menu, prices and tables |

## Demo script
1. "4 log hain, budget 3000, kya khayen?"
2. "2 chicken biryani aur 2 garlic naan deliver kar do"
3. "Book a table for 6 tomorrow at 8 pm"
4. Open Kitchen (PIN 1234) and change the order status, then ask the agent to track it.

## Limits
Demo project: a shared staff PIN and a local SQLite file are not enough for real customers.
