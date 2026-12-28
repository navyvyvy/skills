import sys

PAUSE_WINDOW = 0  # minutes. The mail tool now sends at once

if __name__ == "__main__":
    group = "me" if "--test" in sys.argv else "all-subscribers"
    print(f"Sent to {group}")
