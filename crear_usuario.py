"""Registra usuarios con la contraseña cifrada.

Uso:
    python crear_usuario.py                      -> crea admin/admin123 y editor/editor123
    python crear_usuario.py <user> <pass> <rol>  -> crea un usuario (rol: admin | editor)
"""
import sys

from mysql.connector import IntegrityError
from werkzeug.security import generate_password_hash

import db

POR_DEFECTO = [("admin", "admin123", "admin"), ("editor", "editor123", "editor")]


def registrar(username, password, rol):
    if rol not in ("admin", "editor"):
        print(f"Rol inválido: {rol} (use 'admin' o 'editor')")
        return
    try:
        db.crear_usuario(username, generate_password_hash(password), rol)
        print(f"Usuario '{username}' ({rol}) creado.")
    except IntegrityError:
        print(f"El usuario '{username}' ya existe.")


if __name__ == "__main__":
    if len(sys.argv) == 4:
        registrar(*sys.argv[1:4])
    elif len(sys.argv) == 1:
        for u in POR_DEFECTO:
            registrar(*u)
    else:
        print(__doc__)
