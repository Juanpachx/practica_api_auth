"""Decorador de autorización por roles."""
from functools import wraps

from flask import jsonify
from flask_jwt_extended import get_jwt, verify_jwt_in_request


def roles_requeridos(*roles):
    """Exige un JWT válido cuyo claim 'rol' esté entre los roles indicados."""
    def decorador(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            verify_jwt_in_request()          # 401 si falta, es inválido o expiró
            if get_jwt().get("rol") not in roles:
                return jsonify({"error": "No tienes permisos para esta acción"}), 403
            return fn(*args, **kwargs)
        return wrapper
    return decorador
