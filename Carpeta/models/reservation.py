from models.database import query_all, query_one, execute


class Reservation:
    """Model for reservas table."""

    @staticmethod
    def get_all():
        return query_all(
            """
            SELECT r.*, h.nombre as huesped_nombre, h.apellido as huesped_apellido,
                   h.email as huesped_email, h.telefono as huesped_telefono,
                   hab.numero as habitacion_numero, hab.tipo as habitacion_tipo
            FROM reservas r
            JOIN huespedes h ON r.huesped_id = h.id
            JOIN habitaciones hab ON r.habitacion_id = hab.id
            ORDER BY r.fecha_reserva DESC
            """
        )

    @staticmethod
    def get_by_id(reservation_id):
        return query_one(
            """
            SELECT r.*, h.nombre as huesped_nombre, h.apellido as huesped_apellido,
                   h.email as huesped_email, h.telefono as huesped_telefono,
                   hab.numero as habitacion_numero, hab.tipo as habitacion_tipo,
                   hab.precio_noche as habitacion_precio
            FROM reservas r
            JOIN huespedes h ON r.huesped_id = h.id
            JOIN habitaciones hab ON r.habitacion_id = hab.id
            WHERE r.id = ?
            """,
            (reservation_id,)
        )

    @staticmethod
    def get_by_huesped(huesped_id):
        return query_all(
            """
            SELECT r.*, hab.numero as habitacion_numero, hab.tipo as habitacion_tipo
            FROM reservas r
            JOIN habitaciones hab ON r.habitacion_id = hab.id
            WHERE r.huesped_id = ?
            ORDER BY r.fecha_reserva DESC
            """,
            (huesped_id,)
        )

    @staticmethod
    def get_by_habitacion(habitacion_id):
        return query_all(
            """
            SELECT r.*, h.nombre as huesped_nombre, h.apellido as huesped_apellido
            FROM reservas r
            JOIN huespedes h ON r.huesped_id = h.id
            WHERE r.habitacion_id = ?
            ORDER BY r.fecha_entrada ASC
            """,
            (habitacion_id,)
        )

    @staticmethod
    def create(huesped_id, habitacion_id, fecha_entrada, fecha_salida,
               precio_total, estado='pendiente', notas=None):
        return execute(
            "INSERT INTO reservas (huesped_id, habitacion_id, fecha_entrada, fecha_salida, "
            "estado, precio_total, notas) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (huesped_id, habitacion_id, fecha_entrada, fecha_salida, estado, precio_total, notas)
        )

    @staticmethod
    def update(reservation_id, **kwargs):
        if not kwargs:
            return False
        fields = ", ".join(f"{k} = ?" for k in kwargs.keys())
        values = list(kwargs.values())
        values.append(reservation_id)
        execute(
            f"UPDATE reservas SET {fields} WHERE id = ?",
            tuple(values)
        )
        return True

    @staticmethod
    def delete(reservation_id):
        execute("DELETE FROM reservas WHERE id = ?", (reservation_id,))
        return True

    @staticmethod
    def check_overlap(habitacion_id, fecha_entrada, fecha_salida, exclude_id=None):
        """Check if there's an overlapping reservation for a room."""
        if exclude_id:
            row = query_one(
                """
                SELECT id FROM reservas
                WHERE habitacion_id = ? AND estado != 'cancelada' AND id != ?
                AND fecha_entrada <= ? AND fecha_salida >= ?
                """,
                (habitacion_id, exclude_id, fecha_salida, fecha_entrada)
            )
        else:
            row = query_one(
                """
                SELECT id FROM reservas
                WHERE habitacion_id = ? AND estado != 'cancelada'
                AND fecha_entrada <= ? AND fecha_salida >= ?
                """,
                (habitacion_id, fecha_salida, fecha_entrada)
            )
        return row is not None

    @staticmethod
    def get_by_status(estado):
        return query_all(
            """
            SELECT r.*, h.nombre as huesped_nombre, h.apellido as huesped_apellido,
                   hab.numero as habitacion_numero
            FROM reservas r
            JOIN huespedes h ON r.huesped_id = h.id
            JOIN habitaciones hab ON r.habitacion_id = hab.id
            WHERE r.estado = ?
            ORDER BY r.fecha_entrada ASC
            """,
            (estado,)
        )