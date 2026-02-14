import socket
import ssl
import os

SERVER = 'irc.chat.twitch.tv'
PORT = 6697
NICK = 'justinfan2137'
CHANNEL = os.getenv('TWITCH_CHANNEL', 'zynei__')

CH_HOST = os.getenv('CH_HOST', 'localhost')
CH_DB = os.getenv('CH_DB', 'twitch_logs')
CH_USER = os.getenv('CH_USER', 'default')
CH_PASSWORD = os.getenv('CH_PASSWORD', '')

def get_connection():
    context = ssl.create_default_context()
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s = context.wrap_socket(sock, server_hostname=SERVER)

    s.connect((SERVER, PORT))
    s.send(f"NICK {NICK}\r\n".encode('utf-8'))
    s.send("CAP REQ :twitch.tv/tags twitch.tv/commands\r\n".encode('utf-8'))
    s.send(f"JOIN #{CHANNEL}\r\n".encode('utf-8'))

    return s