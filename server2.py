from socket import *

# TCP control port (START / END) كما هو مطلوب في السؤال
tcpPort = 8090

# UDP data port (إرسال الأرقام 0 .. 1000000)
# ممكن يكون نفس رقم Port لأن البروتوكول مختلف (TCP vs UDP)
udpPort = 8090

# Counters
received = 0
wrong_order = 0
last_number = -1


def udp_server():
    """
    UDP server:
    يستقبل الأرقام من 0 .. 1000000
    ويحسب:
        - عدد الأرقام المستلمة
        - عدد الباكِتات التي وصلت بترتيب خاطئ
    """
    global received, wrong_order, last_number

    UDP_Socket = socket(AF_INET, SOCK_DGRAM)
    UDP_Socket.bind(('', udpPort))
    UDP_Socket.settimeout(1.5)

    print("[UDP] Server started on port", udpPort)
    consecutive_timeouts = 0

    while True:
        try:
            # استقبل رقم
            message, clientAddress = UDP_Socket.recvfrom(2048)
            consecutive_timeouts = 0

            num = int(message.decode())
            received += 1

            # لو الرقم الجديد أقل أو يساوي السابق => out-of-order
            if num <= last_number:
                wrong_order += 1

            last_number = num

        except timeout:
            # لو صار أكثر من timeout متتالي نفترض إن الإرسال خلص
            consecutive_timeouts += 1
            if consecutive_timeouts >= 2:
                print("[UDP] No more packets received, stopping...")
                break

        except Exception as e:
            print("[UDP] Error:", e)
            break

    UDP_Socket.close()
    print("[UDP] Server stopped")


def tcp_server():
    """
    TCP server:
    ينتظر رسائل START و END على البورت 8090
    """
    global received, wrong_order, last_number

    TCP_Socket = socket(AF_INET, SOCK_STREAM)
    TCP_Socket.bind(('', tcpPort))
    TCP_Socket.listen(1)

    print("[TCP] Server listening on port", tcpPort)

    while True:
        connectionSocket, addr = TCP_Socket.accept()
        message = connectionSocket.recv(2048)
        connectionSocket.close()

        if message == b'START':
            print("TCP START received from", addr)
            # تصفير العدادات قبل كل إرسال جديد
            received = 0
            wrong_order = 0
            last_number = -1

            # تشغيل UDP server لاستقبال الأرقام
            udp_server()

        elif message == b'END':
            print("TCP END received from", addr)
            print("\n========= SERVER SUMMARY =========")
            print("Numbers received:", received)
            print("Out-of-order packets:", wrong_order)
            print("===================================")

        else:
            print("[TCP] Unknown message received:", message)


if __name__ == "__main__":
    tcp_server()
