import os
import sys
import argparse
import uuid
import json
import sqlite3
import time
from pathlib import Path

# Add the telecom-chatbot directory to sys.path so we can import chatbot modules
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "telecom-chatbot")))

# ANSI Colors
COLOR_RESET = "\033[0m"
COLOR_BOLD = "\033[1m"
COLOR_RED = "\033[91m"
COLOR_GREEN = "\033[92m"
COLOR_YELLOW = "\033[93m"
COLOR_BLUE = "\033[94m"
COLOR_MAGENTA = "\033[95m"
COLOR_CYAN = "\033[96m"

def print_color(text, color):
    print(f"{color}{text}{COLOR_RESET}")

def print_header(title):
    border = "=" * len(title)
    print_color(f"\n{border}\n{title}\n{border}", COLOR_BOLD + COLOR_MAGENTA)

def get_db_path():
    try:
        from chatbot.app.config.settings import settings
        return settings.DB_PATH
    except ImportError:
        # Fallback to default path relative to this script
        return Path(__file__).resolve().parent / "telecom-chatbot" / "telecom.db"

def print_table(title, columns, rows):
    print_header(title)
    if not rows:
        print_color("No data found.", COLOR_YELLOW)
        return

    # Calculate column widths
    col_widths = {col: len(col) for col in columns}
    for row in rows:
        for idx, val in enumerate(row):
            col = columns[idx]
            col_widths[col] = max(col_widths[col], len(str(val if val is not None else "")))

    # Format line separator
    separator_parts = ["-" * (col_widths[col] + 2) for col in columns]
    separator = "+" + "+".join(separator_parts) + "+"

    # Print header row
    header_parts = [f" {col.ljust(col_widths[col])} " for col in columns]
    header = "|" + "|".join(header_parts) + "|"

    print_color(separator, COLOR_BLUE)
    print_color(header, COLOR_BOLD + COLOR_BLUE)
    print_color(separator, COLOR_BLUE)

    # Print rows
    for row in rows:
        row_parts = [f" {str(val if val is not None else '').ljust(col_widths[columns[idx]])} " for idx, val in enumerate(row)]
        row_str = "|" + "|".join(row_parts) + "|"
        print(row_str)

    print_color(separator, COLOR_BLUE)

def inspect_db():
    db_path = get_db_path()
    if not os.path.exists(db_path):
        print_color(f"Database file not found at {db_path}", COLOR_RED)
        return

    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        # Users table
        cursor.execute("SELECT id, name, phone, email, account_status FROM users;")
        print_table("USERS TABLE", ["ID", "Name", "Phone", "Email", "Status"], cursor.fetchall())

        # Balances table
        cursor.execute("SELECT b.id, u.name, b.amount, b.currency, b.data_left_gb, b.talktime_minutes FROM balances b JOIN users u ON b.user_id = u.id;")
        print_table("BALANCES TABLE", ["ID", "User Name", "Balance", "Currency", "Data Remaining (GB)", "Talktime (mins)"], cursor.fetchall())

        # Bills table
        cursor.execute("SELECT b.id, u.name, b.amount, b.due_date, b.status FROM bills b JOIN users u ON b.user_id = u.id;")
        print_table("BILLS TABLE", ["ID", "User Name", "Amount", "Due Date", "Status"], cursor.fetchall())

        # Payments table
        cursor.execute("SELECT p.id, u.name, p.bill_id, p.amount, p.payment_method, p.payment_date, p.status FROM payments p JOIN users u ON p.user_id = u.id;")
        print_table("PAYMENTS TABLE", ["ID", "User Name", "Bill ID", "Amount", "Method", "Date", "Status"], cursor.fetchall())

        conn.close()
    except Exception as e:
        print_color(f"Error inspecting database: {e}", COLOR_RED)

def seed_database():
    print_color("Resetting and seeding SQLite database...", COLOR_YELLOW)
    try:
        from chatbot.app.db.seed import seed_db
        # We need to drop tables manually or handle seeding
        from chatbot.app.db.database import get_db, init_db
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("DROP TABLE IF EXISTS payments;")
            cursor.execute("DROP TABLE IF EXISTS bills;")
            cursor.execute("DROP TABLE IF EXISTS balances;")
            cursor.execute("DROP TABLE IF EXISTS chat_sessions;")
            cursor.execute("DROP TABLE IF EXISTS users;")
        init_db()
        seed_db()
        print_color("Database seeded successfully!", COLOR_GREEN)
    except Exception as e:
        print_color(f"Error seeding database: {e}", COLOR_RED)

def print_user_status(phone_number):
    db_path = get_db_path()
    if not os.path.exists(db_path):
        print_color("Database not found.", COLOR_RED)
        return

    try:
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        # Get User details
        cursor.execute("SELECT id, name, phone, email, account_status FROM users WHERE phone = ?;", (phone_number,))
        user = cursor.fetchone()

        if not user:
            print_color(f"No user found in database with phone {phone_number}", COLOR_YELLOW)
            conn.close()
            return

        user_id = user["id"]
        print_header(f"USER RECORD: {user['name']} ({user['phone']})")
        print(f"Name:        {user['name']}")
        print(f"Email:       {user['email']}")
        print(f"Status:      {user['account_status']}")

        # Balance
        cursor.execute("SELECT amount, currency, data_left_gb, talktime_minutes FROM balances WHERE user_id = ?;", (user_id,))
        balance = cursor.fetchone()
        if balance:
            print(f"Balance:     {balance['currency']} {balance['amount']:.2f}")
            print(f"Data Left:   {balance['data_left_gb']:.2f} GB")
            print(f"Talktime:    {balance['talktime_minutes']} minutes")
        else:
            print("Balance:     No record")

        # Bills
        cursor.execute("SELECT id, amount, due_date, status FROM bills WHERE user_id = ?;", (user_id,))
        bills = cursor.fetchall()
        if bills:
            print("\nBills:")
            for b in bills:
                status_color = COLOR_GREEN if b["status"] == "paid" else (COLOR_RED if b["status"] == "overdue" else COLOR_YELLOW)
                print(f"  - Bill ID {b['id']}: ${b['amount']:.2f} due {b['due_date']} [{status_color}{b['status']}{COLOR_RESET}]")
        else:
            print("\nBills:       No bills found")

        # Payments
        cursor.execute("SELECT id, amount, payment_method, payment_date FROM payments WHERE user_id = ?;", (user_id,))
        payments = cursor.fetchall()
        if payments:
            print("\nPayments History:")
            for p in payments:
                print(f"  - Pay ID {p['id']}: Paid ${p['amount']:.2f} via {p['payment_method']} on {p['payment_date']}")
        else:
            print("\nPayments:    No payments found")

        conn.close()
    except Exception as e:
        print_color(f"Error reading user status: {e}", COLOR_RED)

def invoke_api(message, session_id, phone=None):
    url = "http://127.0.0.1:8000/api/chat"
    payload = {
        "session_id": session_id,
        "message": message
    }
    if phone:
        payload["phone"] = phone

    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    try:
        with urllib.request.urlopen(req) as res:
            response_data = json.loads(res.read().decode("utf-8"))
            return {
                "response": response_data.get("response"),
                "intent": response_data.get("intent"),
                "user_linked": response_data.get("user_linked"),
                "user_details": response_data.get("user_details"),
                "missing_payment_fields": None  # Not returned directly by API model
            }
    except urllib.error.URLError as e:
        print_color(f"\nAPI Error: Could not connect to FastAPI server at {url}.", COLOR_RED)
        print_color("Make sure you run the server using `uv run uvicorn chatbot.app.main:app --reload` first,\nor run this CLI in local mode using --mode local.\n", COLOR_YELLOW)
        raise e

def invoke_local(message, session_id, phone=None):
    # Dynamically import dependencies when needed
    from chatbot.app.graph.builder import compiled_graph
    from langchain_core.messages import HumanMessage

    config = {"configurable": {"thread_id": session_id}}
    inputs = {
        "session_id": session_id,
        "messages": [HumanMessage(content=message)]
    }
    if phone:
        inputs["user_phone"] = phone

    # Run the graph
    final_state = compiled_graph.invoke(inputs, config=config)

    # Extract info
    return {
        "response": final_state.get("response") or "I couldn't formulate a response.",
        "intent": final_state.get("current_intent"),
        "user_linked": final_state.get("user_id") is not None,
        "user_details": final_state.get("user_info"),
        "missing_payment_fields": final_state.get("missing_payment_fields")
    }

def print_response_details(result):
    print_color(f"\nBot: {result['response']}", COLOR_GREEN)
    
    # Metadata details
    print_color(f"  [Intent: {result['intent'] or 'None'}]"
                f" [Linked: {result['user_linked']}]"
                + (f" [User: {result['user_details'].get('name') if result['user_details'] else 'N/A'}]" if result['user_linked'] else ""), 
                COLOR_YELLOW)
    if result.get("missing_payment_fields"):
        print_color(f"  [Missing Fields for Payment: {result['missing_payment_fields']}]", COLOR_RED)

def run_demo_mode(mode):
    print_header("RUNNING AUTOMATED CHATBOT DEMO")
    session_id = f"demo_session_{uuid.uuid4().hex[:6]}"
    
    # Auto-seed first to ensure fresh data
    seed_database()

    steps = [
        # Scenario 1: Unauthenticated request for balance
        {
            "desc": "Step 1: Check balance without login/authentication",
            "message": "Hi, can I check my current balance?",
            "phone": None
        },
        # Scenario 2: Supply Jane Smith's phone number to authenticate and check balance
        {
            "desc": "Step 2: Authenticate by providing Jane Smith's phone number",
            "message": "My phone number is +1987654321",
            "phone": "+1987654321"
        },
        # Scenario 3: Request Jane's balance again (now authenticated)
        {
            "desc": "Step 3: Query balance again now that we are linked",
            "message": "Can I check my current balance details now?",
            "phone": None
        },
        # Scenario 4: Query unpaid bills
        {
            "desc": "Step 4: Ask about unpaid/outstanding bills",
            "message": "Do I have any unpaid bills?",
            "phone": None
        },
        # Scenario 5: Make a bill payment
        {
            "desc": "Step 5: Initiate paying the unpaid bill",
            "message": "I want to pay my unpaid bill using credit_card",
            "phone": None
        }
    ]

    for idx, step in enumerate(steps, 1):
        print_color(f"\n--- {step['desc']} ---", COLOR_BOLD + COLOR_MAGENTA)
        print_color(f"You: {step['message']}" + (f" [Payload Phone: {step['phone']}]" if step['phone'] else ""), COLOR_CYAN)
        
        try:
            if mode == "api":
                result = invoke_api(step["message"], session_id, step["phone"])
            else:
                result = invoke_local(step["message"], session_id, step["phone"])
            
            print_response_details(result)
        except Exception as e:
            import traceback
            traceback.print_exc()
            print_color(f"Demo aborted due to error: {e}", COLOR_RED)
            return

        time.sleep(2.5)

    print_header("DEMO SUCCEEDED - DATABASE STATUS AFTER PAYMENT")
    print_user_status("+1987654321")

def main():
    parser = argparse.ArgumentParser(description="Telecom Chatbot Interactive Testing CLI")
    parser.add_argument(
        "--mode",
        choices=["local", "api"],
        default="local",
        help="Run mode. 'local' runs the LangGraph directly in-process. 'api' requests a running FastAPI server."
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Run the automated demonstration walkthrough scenarios."
    )
    args = parser.parse_args()

    if args.demo:
        run_demo_mode(args.mode)
        return

    # Print start message
    print_header("TELECOM CHATBOT INTERACTIVE TESTING CLI")
    print_color(f"Mode:  {args.mode.upper()}", COLOR_BOLD + COLOR_BLUE)
    print_color("Type /help to see all interactive commands, or /exit to quit.\n", COLOR_YELLOW)

    # Initialize session variables
    session_id = f"cli_session_{uuid.uuid4().hex[:6]}"
    pending_phone = None
    active_phone = None

    while True:
        try:
            prompt_str = f"{COLOR_BOLD}{COLOR_CYAN}You"
            if active_phone:
                prompt_str += f" ({active_phone})"
            if pending_phone:
                prompt_str += f" [pending phone: {pending_phone}]"
            prompt_str += f" > {COLOR_RESET}"

            user_input = input(prompt_str).strip()
            
            if not user_input:
                continue

            # Check for commands
            if user_input.startswith("/"):
                parts = user_input.split(maxsplit=1)
                cmd = parts[0].lower()
                arg = parts[1] if len(parts) > 1 else ""

                if cmd in ("/exit", "/quit"):
                    print_color("Goodbye!", COLOR_BOLD + COLOR_MAGENTA)
                    break
                elif cmd == "/help":
                    print_header("COMMANDS HELP MENU")
                    print("  /help           - Print this help menu")
                    print("  /reset          - Start a new session (clears conversation history)")
                    print("  /phone <num>    - Set phone number parameter to link in the next request (e.g. /phone +1234567890)")
                    print("  /status         - View current database records for the active linked user")
                    print("  /db             - Inspect and print all tables in SQLite database")
                    print("  /seed           - Re-initialize and seed database with original mock data")
                    print("  /exit, /quit    - Exit the CLI tool")
                elif cmd == "/reset":
                    session_id = f"cli_session_{uuid.uuid4().hex[:6]}"
                    pending_phone = None
                    active_phone = None
                    print_color(f"Session reset. New Session ID: {session_id}", COLOR_GREEN)
                elif cmd == "/phone":
                    if not arg:
                        print_color("Usage: /phone <phone_number>", COLOR_RED)
                    else:
                        pending_phone = arg
                        print_color(f"Phone number set to {pending_phone}. It will be sent with your next message.", COLOR_GREEN)
                elif cmd == "/status":
                    if active_phone:
                        print_user_status(active_phone)
                    elif pending_phone:
                        print_user_status(pending_phone)
                    else:
                        print_color("No user is currently active or pending. Set one with /phone <number> or chat with the bot.", COLOR_YELLOW)
                elif cmd == "/db":
                    inspect_db()
                elif cmd == "/seed":
                    seed_database()
                    # If we seeded, let's reset our current session linking to prevent stale state issues
                    session_id = f"cli_session_{uuid.uuid4().hex[:6]}"
                    pending_phone = None
                    active_phone = None
                    print_color(f"Database reset complete. Started new session: {session_id}", COLOR_GREEN)
                else:
                    print_color(f"Unknown command: {cmd}. Type /help for assistance.", COLOR_RED)
                continue

            # Process chat message
            if not pending_phone and not active_phone:
                import re
                phone_match = re.search(r"\+?\d{10,15}", user_input)
                if phone_match:
                    pending_phone = phone_match.group(0)
                    print_color(f"  [CLI Auto-detected phone: {pending_phone}]", COLOR_YELLOW)

            if args.mode == "api":
                result = invoke_api(user_input, session_id, pending_phone)
            else:
                result = invoke_local(user_input, session_id, pending_phone)

            # If user phone was sent and it successfully linked, capture active_phone
            if pending_phone and result["user_linked"]:
                active_phone = pending_phone
                pending_phone = None
            elif result["user_linked"] and result["user_details"]:
                # If backend linked the user internally via message detection
                active_phone = result["user_details"].get("phone")

            print_response_details(result)

        except KeyboardInterrupt:
            print_color("\nUse /exit to quit.", COLOR_YELLOW)
        except Exception as e:
            print_color(f"\nAn error occurred: {e}", COLOR_RED)

if __name__ == "__main__":
    main()
