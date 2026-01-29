from flask import Flask, request
import logging

app = Flask(__name__)

# -------- LOG CONFIG ----------
logging.basicConfig(
    filename="requests.log",
    level=logging.INFO,
    format="%(asctime)s | %(message)s"
)


@app.before_request
def log_everything():
    logging.info(
        f"{request.remote_addr} | "
        f"{request.method} | "
        f"{request.full_path} | "
        f"Headers={dict(request.headers)} | "
        f"Body={request.get_data(as_text=True)}"
    )

    print(
        f"[{request.method}] {request.full_path} "
        f"from {request.remote_addr}"
    )

# -------- CATCH ALL ----------


@app.route("/", defaults={"path": ""}, methods=["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS"])
@app.route("/<path:path>", methods=["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS"])
def catch_all(path):
    return {"status": "logged"}, 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
