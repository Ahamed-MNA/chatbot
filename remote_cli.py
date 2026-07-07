import sys
import uuid
import json
import urllib.request
import urllib.error
import argparse
import re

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

def invoke_api(url, message, session_id, phone=None):
    # Ensure endpoint is correctly formed
    endpoint = url.rstrip("/")
    if not endpoint.endswith("/api/chat"):
        endpoint = f"{endpoint}/api/chat"
        
    payload = {
        "session_id": session_id,
        "message": message
    }
    if phone:
        payload["phone"] = phone

    req = urllib.request.Request(
        endpoint,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
            # Bypass headers for localtunnel / ngrok landing pages
            "Bypass-Tunnel-Reminder": "true",
            "ngrok-skip-browser-warning": "true"
        },
        method="POST"
    )

    try:
        with urllib.request.urlopen(req) as res:
            response_data = json.loads(res.read().decode("utf-8"))
            return {
                "response": response_data.get("response"),
                "intent": response_data.get("intent"),
                "user_linked": response_data.get("user_linked"),
                "user_details": response_data.get("user_details")
            }
    except urllib.error.HTTPError as e:
        print_color(f"\nAPI Error: Server returned status code {e.code}.", COLOR_RED)
        try:
            error_body = e.read().decode("utf-8")
            print_color(f"Details: {error_body}", COLOR_RED)
        except Exception:
            pass
        raise e
    except urllib.error.URLError as e:
        print_color(f"\nConnection Error: Could not connect to remote API at {endpoint}.", COLOR_RED)
        print_color("Please verify that your tunnel URL is correct and the server is running.\n", COLOR_YELLOW)
        raise e

def print_response_details(result):
    print_color(f"\nBot: {result['response']}", COLOR_GREEN)
    
    # Metadata details
    metadata = f"  [Intent: {result['intent'] or 'None'}] [Linked: {result['user_linked']}]"
    if result['user_linked'] and result['user_details']:
        metadata += f" [User: {result['user_details'].get('name', 'N/A')}]"
    print_color(metadata, COLOR_YELLOW)

def main():
    parser = argparse.ArgumentParser(description="Telecom Chatbot Remote Client CLI")
    parser.add_argument(
        "--url",
        required=True,
        help="The public tunnel URL (e.g., https://glorious-words-rhyme.localtunnel.me or ngrok URL)"
    )
    args = parser.parse_args()

    print_header("TELECOM CHATBOT REMOTE CLIENT CLI")
    print_color(f"API Target: {args.url}", COLOR_BOLD + COLOR_BLUE)
    print_color("Type /help to see commands, or /exit to quit.\n", COLOR_YELLOW)

    # Initialize session variables
    session_id = f"remote_session_{uuid.uuid4().hex[:6]}"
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

            # Command Handling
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
                    print("  /exit, /quit    - Exit the CLI tool")
                elif cmd == "/reset":
                    session_id = f"remote_session_{uuid.uuid4().hex[:6]}"
                    pending_phone = None
                    active_phone = None
                    print_color(f"Session reset. New Session ID: {session_id}", COLOR_GREEN)
                elif cmd == "/phone":
                    if not arg:
                        print_color("Usage: /phone <phone_number>", COLOR_RED)
                    else:
                        pending_phone = arg
                        print_color(f"Phone number set to {pending_phone}. It will be sent with your next message.", COLOR_GREEN)
                else:
                    print_color(f"Unknown command: {cmd}. Type /help for assistance.", COLOR_RED)
                continue

            # Auto-detect phone in input text to assist flow
            if not pending_phone and not active_phone:
                phone_match = re.search(r"\+?\d{10,15}", user_input)
                if phone_match:
                    pending_phone = phone_match.group(0)
                    print_color(f"  [CLI Auto-detected phone: {pending_phone}]", COLOR_YELLOW)

            # Send request
            result = invoke_api(args.url, user_input, session_id, pending_phone)

            # Capture linking details
            if pending_phone and result["user_linked"]:
                active_phone = pending_phone
                pending_phone = None
            elif result["user_linked"] and result["user_details"]:
                active_phone = result["user_details"].get("phone")

            print_response_details(result)

        except KeyboardInterrupt:
            print_color("\nUse /exit to quit.", COLOR_YELLOW)
        except Exception:
            # Errors are already printed by invoke_api
            pass

if __name__ == "__main__":
    main()
