from socket import *
import time

# نفس البورتات المستخدمة في server2.py
tcpPort = 8090
udpPort = 8090

print("[CLIENT] Connecting to TCP server on port", tcpPort, "and sending START...")

# 1) إرسال START عبر TCP
tcp_client = socket(AF_INET, SOCK_STREAM)
tcp_client.connect(('127.0.0.1', tcpPort))
tcp_client.send(b'START')
tcp_client.close()

print("[CLIENT] START sent. Waiting 0.5 seconds before sending UDP packets...")
time.sleep(0.5)

# 2) إرسال الأعداد من 0 إلى 1,000,000 عبر UDP
udp_client = socket(AF_INET, SOCK_DGRAM)
print("[CLIENT] Sending numbers 0..1000000 via UDP on port", udpPort, "...")
for i in range(1000001):  # 0 .. 1000000 (شاملة)
    udp_client.sendto(str(i).encode(), ('127.0.0.1', udpPort))
udp_client.close()
print("[CLIENT] Finished sending UDP numbers.")

# 3) إرسال END عبر TCP
print("[CLIENT] Connecting to TCP server again to send END...")
tcp_client = socket(AF_INET, SOCK_STREAM)
tcp_client.connect(('127.0.0.1', tcpPort))
tcp_client.send(b'END')
tcp_client.close()
print("[CLIENT] END sent. Client finished.")
