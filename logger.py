from utils import get_connection
from utils import CH_DB, CH_HOST, CH_PASSWORD, CH_USER
from clickhouse_driver import Client
from datetime import datetime
import time

def setup_db():
    client = Client(host=CH_HOST, user=CH_USER, password=CH_PASSWORD, settings={'async_insert': 1, 'wait_for_async_insert': 0})
    client.execute(f'CREATE DATABASE IF NOT EXISTS {CH_DB}')
    
    sql_create = f'''
    CREATE TABLE IF NOT EXISTS {CH_DB}.chat_messages (
        timestamp DateTime,
        channel String,
        username String,
        message String
    ) ENGINE = MergeTree()
    ORDER BY timestamp
    '''
    client.execute(sql_create)
    return client

def main():
    try:
        ch_client = setup_db()
        print(f"[*] Połączono z ClickHouse: {CH_DB}")
    except Exception as e:
        print(f"[!] Błąd ClickHouse: {e}")
        return

    s = get_connection()
    reader = s.makefile(encoding='utf-8')

    for line in reader:
        
        if "PING" in line:
            s.send("PONG :tmi.twitch.tv\r\n".encode('utf-8'))
            continue

        if "PRIVMSG" in line:
            handle_message(line, ch_client)

def handle_message(line, ch_client):
    parts = line.split("PRIVMSG", 1)
                    
    prefix = parts[0]
    if "!" in prefix:
        username = prefix.split("!")[0].replace(":", "")
    else:
        return
    
    rest = parts[1].strip()
    
    if " :" in rest:
        channel_part, message_content = rest.split(" :", 1)
        channel = channel_part.strip().replace("#", "")
    else:
        return

    msg = {
        'timestamp': datetime.now(),
        'channel': channel,
        'username': username,
        'message': message_content
    }

    ch_client.execute(
            f'INSERT INTO {CH_DB}.chat_messages (timestamp, channel, username, message) VALUES',
            msg
        )
            
if __name__ == "__main__":
    main()