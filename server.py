import socket
import hashlib
import uuid

HOST = "0.0.0.0"
PORT = 8099

sessions = {}

# ========================= Helpers ========================= #

def build_response(body_bytes, status="200 OK", content_type="text/html", extra_headers=None):
    # ✅ add charset for html/css so Arabic shows correctly
    ct = content_type.lower()
    if ct.startswith("text/html"):
        content_type = "text/html; charset=utf-8"
    elif ct.startswith("text/css"):
        content_type = "text/css; charset=utf-8"

    headers = [
        f"HTTP/1.1 {status}",
        f"Content-Type: {content_type}",
        f"Content-Length: {len(body_bytes)}",
        "Connection: close",
    ]
    if extra_headers:
        for k, v in extra_headers.items():
            headers.append(f"{k}: {v}")

    header_text = "\r\n".join(headers) + "\r\n\r\n"
    return header_text.encode("utf-8") + body_bytes


def guess_content_type(filename: str) -> str:
    fn = filename.lower()
    if fn.endswith(".html"):
        return "text/html"
    if fn.endswith(".css"):
        return "text/css"
    if fn.endswith(".png"):
        return "image/png"
    if fn.endswith(".jpg") or fn.endswith(".jpeg"):
        return "image/jpeg"
    return "application/octet-stream"


def send_file_response(filename: str):
    try:
        with open(filename, "rb") as f:
            body = f.read()
        ctype = guess_content_type(filename)
        return build_response(body, "200 OK", ctype)
    except FileNotFoundError:
        return None


def parse_form(body_text: str) -> dict:
    data = {}
    if not body_text:
        return data
    for pair in body_text.split("&"):
        if "=" in pair:
            k, v = pair.split("=", 1)
            data[k] = v
    return data


def load_users() -> dict:
    users = {}
    try:
        with open("data.txt", "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or ":" not in line:
                    continue
                username, hashed = line.split(":", 1)
                users[username] = hashed
    except FileNotFoundError:
        pass
    return users


def parse_cookies(cookie_header: str) -> dict:
    cookies = {}
    if not cookie_header:
        return cookies
    for part in cookie_header.split(";"):
        if "=" in part:
            name, value = part.strip().split("=", 1)
            cookies[name] = value
    return cookies


def make_404_response(client_ip: str, client_port: int):
    html = f"""
<html>
<head>
  <meta charset="UTF-8">
  <title>Error 404</title>
</head>
<body>
  <h1 style="color:red;">الملف غير موجود</h1>
  <p><b>أعضاء المجموعة:</b> بَسَمات 1231850، سيلين 1230867، لين 1232451</p>
  <p>IP: <b>{client_ip}</b> — Port: <b>{client_port}</b></p>
</body>
</html>
"""
    return build_response(html.encode("utf-8"), "404 Not Found", "text/html")


# ========================= Register / Login ========================= #

def handle_register(body_text: str):
    form = parse_form(body_text)
    username = form.get("username", "").strip()
    password = form.get("password", "")

    if not username or not password:
        msg = "<html><body><h3>Invalid username or password</h3></body></html>".encode("utf-8")
        return build_response(msg, "400 Bad Request")

    users = load_users()
    if username in users:
        msg = "<html><body><h3>User already exists</h3></body></html>".encode("utf-8")
        return build_response(msg, "400 Bad Request")

    hashed = hashlib.sha256(password.encode("utf-8")).hexdigest()
    with open("data.txt", "a", encoding="utf-8") as f:
        f.write(f"{username}:{hashed}\n")

    msg = "<html><body><h3>Registered Successfully!</h3><a href='/login.html'>Go to login</a></body></html>".encode("utf-8")
    return build_response(msg)


def handle_login(body_text: str):
    form = parse_form(body_text)
    username = form.get("username", "").strip()
    password = form.get("password", "")

    if not username or not password:
        msg = "<html><body><h3>Invalid username or password</h3></body></html>".encode("utf-8")
        return build_response(msg, "400 Bad Request")

    users = load_users()
    hashed_input = hashlib.sha256(password.encode("utf-8")).hexdigest()

    if username not in users or users[username] != hashed_input:
        msg = "<html><body><h3>Wrong username or password</h3><a href='/login.html'>Try again</a></body></html>".encode("utf-8")
        return build_response(msg, "401 Unauthorized")

    session_id = uuid.uuid4().hex
    sessions[session_id] = username

    try:
        with open("protected.html", "rb") as f:
            body = f.read()
    except FileNotFoundError:
        body = f"<html><body><h2>Welcome {username}, you are logged in.</h2></body></html>".encode("utf-8")

    extra_headers = {"Set-Cookie": f"session_id={session_id}; Path=/; HttpOnly"}
    return build_response(body, "200 OK", "text/html", extra_headers)


def handle_protected(headers: dict):
    cookie_header = headers.get("Cookie")
    cookies = parse_cookies(cookie_header)
    session_id = cookies.get("session_id")

    if not session_id or session_id not in sessions:
        msg = "<html><body><h3>You must login first.</h3><a href='/login.html'>Login</a></body></html>".encode("utf-8")
        return build_response(msg, "401 Unauthorized")

    try:
        with open("protected.html", "rb") as f:
            body = f.read()
    except FileNotFoundError:
        username = sessions.get(session_id, "user")
        body = f"<html><body><h2>Welcome {username}</h2></body></html>".encode("utf-8")

    return build_response(body)


def handle_logout(headers: dict):
    cookie_header = headers.get("Cookie")
    cookies = parse_cookies(cookie_header)
    session_id = cookies.get("session_id")

    if session_id and session_id in sessions:
        del sessions[session_id]

    body = "<html><body><h3>You are logged out.</h3><a href='/login.html'>Login again</a></body></html>".encode("utf-8")
    extra_headers = {"Set-Cookie": "session_id=deleted; Path=/; Max-Age=0"}
    return build_response(body, extra_headers=extra_headers)


# ========================= Request Handler ========================= #

def handle_client(conn: socket.socket, addr):
    client_ip, client_port = addr

    request_data = conn.recv(8192)
    if not request_data:
        conn.close()
        return

    text = request_data.decode("utf-8", errors="ignore")

    lines = text.split("\r\n")
    if not lines or len(lines[0].split(" ")) < 3:
        response = build_response(b"Bad Request", "400 Bad Request")
        conn.sendall(response)
        conn.close()
        return

    method, path, version = lines[0].split(" ", 2)
    path = path.split("?", 1)[0]

    headers = {}
    i = 1
    while i < len(lines) and lines[i] != "":
        if ":" in lines[i]:
            k, v = lines[i].split(":", 1)
            headers[k.strip()] = v.strip()
        i += 1

    body_text = text.split("\r\n\r\n", 1)[1] if "\r\n\r\n" in text else ""

    if method == "GET":

        if path == "/chat":
            extra = {"Location": "https://chatgpt.com"}
            response = build_response(b"<html><body>Redirecting...</body></html>", "307 Temporary Redirect", extra_headers=extra)

        elif path == "/cf":
            extra = {"Location": "https://www.cloudflare.com/"}
            response = build_response(b"<html><body>Redirecting...</body></html>", "307 Temporary Redirect", extra_headers=extra)

        elif path == "/rt":
            extra = {"Location": "https://ritaj.birzeit.edu/"}
            response = build_response(b"<html><body>Redirecting...</body></html>", "307 Temporary Redirect", extra_headers=extra)

        elif path in ("/", "/main_en.html", "/index.html", "/en"):
            resp = send_file_response("main_en.html")
            response = resp if resp else make_404_response(client_ip, client_port)

        elif path == "/ar":
            resp = send_file_response("main_ar.html")
            response = resp if resp else make_404_response(client_ip, client_port)

        elif path in ("/login", "/login.html"):
            resp = send_file_response("login.html")
            response = resp if resp else make_404_response(client_ip, client_port)

        elif path in ("/register", "/register.html"):
            resp = send_file_response("register.html")
            response = resp if resp else make_404_response(client_ip, client_port)

        elif path == "/protected.html":
            response = handle_protected(headers)

        elif path == "/logout":
            response = handle_logout(headers)

        elif any(path.lower().endswith(ext) for ext in (".html", ".css", ".png", ".jpg", ".jpeg")):
            filename = path.lstrip("/")
            resp = send_file_response(filename)
            response = resp if resp else make_404_response(client_ip, client_port)

        else:
            response = make_404_response(client_ip, client_port)

    elif method == "POST":
        if path == "/register":
            response = handle_register(body_text)
        elif path == "/login":
            response = handle_login(body_text)
        else:
            response = build_response(b"Unknown POST", "400 Bad Request")

    else:
        response = build_response(b"Method Not Allowed", "405 Method Not Allowed")

    conn.sendall(response)
    conn.close()


def main():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s.bind((HOST, PORT))
        s.listen(5)
        print(f"Server running at http://localhost:{PORT}")

        while True:
            conn, addr = s.accept()
            handle_client(conn, addr)


if __name__ == "__main__":
    main()
