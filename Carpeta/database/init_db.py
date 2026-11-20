import sqlite3
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import DATABASE_PATH, SCHEMA_PATH


def init_database(reset=False):
    """Initialize the SQLite database with schema and seed data."""
    db_dir = os.path.dirname(DATABASE_PATH)
    if not os.path.exists(db_dir):
        os.makedirs(db_dir)

    if reset and os.path.exists(DATABASE_PATH):
        os.remove(DATABASE_PATH)

    conn = sqlite3.connect(DATABASE_PATH)
    conn.execute("PRAGMA foreign_keys = ON")

    with open(SCHEMA_PATH, 'r', encoding='utf-8') as f:
        schema_sql = f.read()

    conn.executescript(schema_sql)
    conn.commit()

    # Seed data - habitaciones de ejemplo
    seed_rooms(conn)

    # Seed data - huespedes de ejemplo
    seed_guests(conn)

    conn.commit()
    conn.close()
    print(f"Database initialized at {DATABASE_PATH}")


def seed_rooms(conn):
    """Insert sample rooms."""
    rooms = [
        (101, 'simple', 1, 45.00, 'Habitación individual con cama doble y vista interna', 'disponible', 1),
        (102, 'doble', 2, 75.00, 'Habitación doble con dos camas individuales', 'disponible', 1),
        (103, 'doble', 2, 75.00, 'Habitación doble con cama matrimonial', 'disponible', 1),
        (104, 'suite', 4, 150.00, 'Suite junior con sala de estar y jacuzzi', 'disponible', 2),
        (105, 'suite', 4, 150.00, 'Suite presidencial con vista al mar', 'disponible', 2),
        (106, 'deluxe', 3, 110.00, 'Habitación deluxe con balcón', 'disponible', 3),
        (107, 'deluxe', 3, 110.00, 'Habitación deluxe con vista al jardín', 'disponible', 3),
        (108, 'simple', 1, 45.00, 'Habitación individual renovada', 'disponible', 1),
        (201, 'doble', 2, 80.00, 'Habitación doble superior', 'disponible', 2),
        (202, 'suite', 4, 160.00, 'Suite ejecutiva', 'disponible', 2),
    ]
    conn.executemany(
        "INSERT INTO habitaciones (numero, tipo, capacidad, precio_noche, descripcion, estado, piso) VALUES (?, ?, ?, ?, ?, ?, ?)",
        rooms
    )


def seed_guests(conn):
    """Insert sample guests."""
    guests = [
        ('Juan', 'Pérez', 'juan.perez@email.com', '555-0101', '12345678', 'DNI', 'Av. Siempre Viva 123', 'Buenos Aires', 'Argentina'),
        ('María', 'González', 'maria.gonzalez@email.com', '555-0102', '87654321', 'DNI', 'Calle Falsa 456', 'Córdoba', 'Argentina'),
        ('Carlos', 'Rodríguez', 'carlos.rodriguez@email.com', '555-0103', '11223344', 'DNI', 'Boulevard 789', 'Rosario', 'Argentina'),
        ('Ana', 'Martínez', 'ana.martinez@email.com', '555-0104', '55667788', 'DNI', 'Plaza Mayor 10', 'Mendoza', 'Argentina'),
        ('Luis', 'Fernández', 'luis.fernandez@email.com', '555-0105', '99887766', 'DNI', 'Calle Libertad 200', 'Salta', 'Argentina'),
    ]
    conn.executemany(
        "INSERT INTO huespedes (nombre, apellido, email, telefono, documento, tipo_documento, direccion, ciudad, pais) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
        guests
    )


if __name__ == '__main__':
    reset = '--reset' in sys.argv
    init_database(reset=reset)