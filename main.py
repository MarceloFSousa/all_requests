import socket
import threading
import logging

HOST = "0.0.0.0"
PORT = 8080
BUFFER_SIZE = 8192

# -------- LOG CONFIG ----------
logging.basicConfig(
    filename="requests.log",
    level=logging.INFO,
    format="%(asctime)s | %(message)s"
)


def handle_client(conn, addr):
    try:
        data = conn.recv(BUFFER_SIZE)
        if not data:
            return

        raw = data.decode(errors="ignore")

        parts = raw.split("\r\n\r\n", 1)
        headers_part = parts[0]
        body = parts[1] if len(parts) > 1 else ""

        lines = headers_part.split("\r\n")
        request_line = lines[0]

        req_parts = request_line.split(" ")
        if len(req_parts) < 2:
            logging.warning(
                f"{addr[0]} | NON-HTTP or MALFORMED DATA | Raw={request_line!r}"
            )
            return

        method = req_parts[0]
        path = req_parts[1]

        headers = {}
        for line in lines[1:]:
            if ":" in line:
                k, v = line.split(":", 1)
                headers[k.strip()] = v.strip()

        logging.info(
            f"{addr[0]} | {method} | {path} | Headers={headers} | Body={body}"
        )

        print(f"[{method}] {path} from {addr[0]}")

        response = (
            "HTTP/1.1 200 OK\r\n"
            "Content-Type: application/json\r\n"
            "Connection: close\r\n"
            "\r\n"
            '{"status":"logged"}'
        )

        conn.sendall(response.encode())

    except Exception as e:
        logging.error(f"ERROR from {addr[0]}: {e}")

    finally:
        conn.close()


def start_server():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s.bind((HOST, PORT))
        s.listen(100)

        print(f"Listening on {HOST}:{PORT}")

        while True:
            conn, addr = s.accept()
            threading.Thread(
                target=handle_client,
                args=(conn, addr),
                daemon=True
            ).start()


if __name__ == "__main__":
    start_server()
