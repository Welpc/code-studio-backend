from flask import Flask, request, jsonify, session
from werkzeug.security import generate_password_hash, check_password_hash
from time import time
from flask_cors import CORS

app = Flask(__name__)
CORS(app, supports_credentials=True)
app.secret_key = "CLAVE_SECRETA_CAMBIAR"

PIN_HASH = generate_password_hash("2023")
CODE_HASH = generate_password_hash("CODE STUDIO")

MAX_INTENTOS = 5
BLOQUEO = 60

@app.before_request
def proteger():
    ahora = time()
    if session.get("bloqueo", 0) > ahora:
        return jsonify({"error": "Bloqueado temporalmente"}), 403

@app.post("/pin")
def pin():
    if check_password_hash(PIN_HASH, request.json.get("pin", "")):
        session["pin_ok"] = True
        session["intentos"] = 0
        return jsonify({"ok": True})
    session["intentos"] = session.get("intentos", 0) + 1
    if session["intentos"] >= MAX_INTENTOS:
        session["bloqueo"] = time() + BLOQUEO
        session["intentos"] = 0
    return jsonify({"ok": False}), 401

@app.post("/code")
def code():
    if not session.get("pin_ok"):
        return jsonify({"error": "No autorizado"}), 403
    if check_password_hash(CODE_HASH, request.json.get("code", "")):
        session["acceso"] = True
        return jsonify({"ok": True})
    return jsonify({"ok": False}), 401

@app.get("/panel")
def panel():
    if not session.get("acceso"):
        return jsonify({"error": "Acceso denegado"}), 403
    return jsonify({"mensaje": "ACCESO CONCEDIDO – CODE STUDIO"})

if __name__ == "__main__":
    app.run()