import re
import datetime
from utils import get_connection

CLEARCHAT_PATTERN = re.compile(r'@(.+?) CLEARCHAT #\w+ :(\w+)')

def main():
    s = get_connection()
    reader = s.makefile(encoding='utf-8')

    for line in reader:
        
        if "PING" in line:
            s.send("PONG :tmi.twitch.tv\r\n".encode('utf-8'))
            continue

        if "CLEARCHAT" in line:
            handle_ban(line)

def handle_ban(line):
    parts = line.split()
    
    if len(parts) > 0 and ":" in parts[-1]:
        username = parts[-1].replace(":", "").strip()
    else:
        return

    tags = parts[0]
    is_timeout = "ban-duration=" in tags

    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    if is_timeout:
        print(f"[{timestamp}] TIMEOUT: {username}")
    else:
        log_msg = f"[{timestamp}] PERMA BAN: {username}"
        print(log_msg)
        
        with open("zbanowani.txt", "a", encoding="utf-8") as f:
            f.write(f"{timestamp} | {username}\n")

if __name__ == "__main__":
    main()