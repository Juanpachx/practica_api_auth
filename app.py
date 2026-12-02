"""Configuración de Flask y JWT, y rutas de la API."""
import os
import re
from datetime import timedelta

from dotenv import load_dotenv
from flask import Flask, jsonify, request
from flask_jwt_extended import JWTManager, create_access_token
from mysql.connector import Error as MySQLError
from werkzeug.security import check_password_hash

import db
from auth import roles_requeridos

load_dotenv()

app = Flask(__name__)
app.config["JWT_SECRET_KEY"] = os.getenv("JWT_SECRET")
app.config["JWT_ACCESS_TOKEN_EXPIRES"] = timedelta(minutes=30)
jwt = JWTManager(app)

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
CAMPOS = ("nombre", "apellido", "correo", "carrera_id")


# ---------- Respuestas JSON para errores de JWT ----------
@jwt.unauthorized_loader
def _sin_token(motivo):
    return jsonify({"error": "Token requerido", "detalle": motivo}), 401


@jwt.invalid_token_loader
def _token_invalido(motivo):
    return jsonify({"error": "Token inválido", "detalle": motivo}), 401


@jwt.expired_token_loader
def _token_expirado(header, payload):
    return jsonify({"error": "El token ha expirado"}), 401


@app.errorhandler(MySQLError)
def _error_bd(e):
    return jsonify({"error": "Error de base de datos", "detalle": str(e)}), 500


# ---------- Validación ----------
def validar_estudiante(datos):
    """Devuelve (respuesta_error, codigo) o (None, None) si todo está bien."""
    if not isinstance(datos, dict):
        return {"error": "Se esperaba un cuerpo JSON"}, 400
    faltan = [c for c in CAMPOS if datos.get(c) in (None, "")]
    if faltan:
        return {"error": "Campos obligatorios faltantes", "campos": faltan}, 400
    if not EMAIL_RE.match(str(datos["correo"])):
        return {"error": "Correo no válido"}, 400
    if not isinstance(datos["carrera_id"], int) or isinstance(datos["carrera_id"], bool):
        return {"error": "carrera_id debe ser un número entero"}, 400
    return None, None


# ---------- Login ----------
@app.route("/api/login", methods=["POST"])
def login():
    datos = request.get_json(silent=True) or {}
    username = datos.get("username")
    password = datos.get("password")
    if not username or not password:
        return jsonify({"error": "username y password son obligatorios"}), 400

    usuario = db.obtener_usuario(username)
    if usuario is None or not check_password_hash(usuario["password_hash"], password):
        return jsonify({"error": "Credenciales incorrectas"}), 401

    token = create_access_token(identity=usuario["username"],
                                additional_claims={"rol": usuario["rol"]})
    return jsonify({"access_token": token}), 200


# ---------- CRUD de estudiantes ----------
@app.route("/api/estudiantes", methods=["GET"])
def listar_estudiantes():
    return jsonify(db.listar_estudiantes()), 200


@app.route("/api/estudiantes", methods=["POST"])
@roles_requeridos("editor", "admin")
def crear_estudiante():
    datos = request.get_json(silent=True)
    error, codigo = validar_estudiante(datos)
    if error:
        return jsonify(error), codigo
    if db.correo_existe(datos["correo"]):
        return jsonify({"error": "El correo ya está registrado"}), 409
    if not db.carrera_existe(datos["carrera_id"]):
        return jsonify({"error": "La carrera no existe"}), 400

    nuevo_id = db.insertar_estudiante(datos["nombre"], datos["apellido"],
                                      datos["correo"], datos["carrera_id"])
    return jsonify(db.obtener_estudiante(nuevo_id)), 201


@app.route("/api/estudiantes/<int:id>", methods=["PUT"])
@roles_requeridos("editor", "admin")
def editar_estudiante(id):
    if db.obtener_estudiante(id) is None:
        return jsonify({"error": "Estudiante no encontrado"}), 404
    datos = request.get_json(silent=True)
    error, codigo = validar_estudiante(datos)
    if error:
        return jsonify(error), codigo
    if db.correo_existe(datos["correo"], excluir_id=id):
        return jsonify({"error": "El correo ya está registrado"}), 409
    if not db.carrera_existe(datos["carrera_id"]):
        return jsonify({"error": "La carrera no existe"}), 400

    db.actualizar_estudiante(id, datos["nombre"], datos["apellido"],
                             datos["correo"], datos["carrera_id"])
    return jsonify(db.obtener_estudiante(id)), 200


@app.route("/api/estudiantes/<int:id>", methods=["DELETE"])
@roles_requeridos("admin")
def eliminar_estudiante(id):
    if db.obtener_estudiante(id) is None:
        return jsonify({"error": "Estudiante no encontrado"}), 404
    db.borrar_estudiante(id)
    return jsonify({"mensaje": "Estudiante eliminado"}), 200


if __name__ == "__main__":
    if not app.config["JWT_SECRET_KEY"]:
        raise SystemExit("Falta JWT_SECRET en el archivo .env")
    app.run(debug=True)
