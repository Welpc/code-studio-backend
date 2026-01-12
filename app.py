from flask import Flask, request, jsonify, session
from werkzeug.security import generate_password_hash, check_password_hash
from time import time
from flask_cors import CORS

app = Flask(__name__)

# 🔐 CAMBIA ESTA URL POR LA DE TU NETLIFY
CORS(
    app,
    supports_credentials=True,
    origins=["https://stalwart-pastelito-94b583.netlify.app/"]
)

# 🔑 Clave secreta para sesiones (puedes cambiarla)
app.secret_key = "9fA!2x#QpL7$RzW_2026_CODE_STUDIO"

# 🔒 Contraseñas hasheadas
PIN_HASH = generate_password_hash("2023")
CODE_HASH = generate_password_hash("CODE STUDIO")

# 🛡️ Protección fuerza bruta
MAX_INTENTOS = 5
BLOQUEO_SEGUNDOS = 60


@app.before_request
def proteger_fuerza_bruta():
    ahora = time()
    bloqueo = session.get("bloqueo_hasta", 0)
    if ahora < bloqueo:
        return jsonify({"error": "Bloqueado temporalmente"}), 403


@app.post("/pin")
def validar_pin():
    pin = request.json.get("pin", "")
    if check_password_hash(PIN_HASH, pin):
        session["pin_ok"] = True
        session["intentos"] = 0
        return jsonify({"ok": True})

    session["intentos"] = session.get("intentos", 0) + 1
    if session["intentos"] >= MAX_INTENTOS:
        session["bloqueo_hasta"] = time() + BLOQUEO_SEGUNDOS
        session["intentos"] = 0

    return jsonify({"ok": False}), 401


@app.post("/code")
def validar_code():
    if not session.get("pin_ok"):
        return jsonify({"error": "No autorizado"}), 403

    code = request.json.get("code", "")
    if check_password_hash(CODE_HASH, code):
        session["acceso"] = True
        return jsonify({"ok": True})

    return jsonify({"ok": False}), 401


@app.get("/panel")
def panel():
    if not session.get("acceso"):
        return jsonify({"error": "Acceso denegado"}), 403

    return jsonify({
        "mensaje": "ACCESO CONCEDIDO – CODE STUDIO"
    })


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)

