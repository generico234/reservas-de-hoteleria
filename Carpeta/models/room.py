from models.database import query_all, query_one, execute


class Room:
    """Model for habitaciones table."""

    @staticmethod
    def get_all():
        return query_all(
            "SELECT * FROM habitaciones ORDER BY numero ASC"
        )

    @staticmethod
    def get_by_id(room_id):
        return query_one(
            "SELECT * FROM habitaciones WHERE id = ?", (room_id,)
        )

    @staticmethod
    def get_by_number(numero):
        return query_one(
            "SELECT * FROM habitaciones WHERE numero = ?", (numero,)
        )

    @staticmethod
    def create(numero, tipo, capacidad, precio_noche, descripcion, estado, piso):
        return execute(
            "INSERT INTO habitaciones (numero, tipo, capacidad, precio_noche, descripcion, estado, piso) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (numero, tipo, capacidad, precio_noche, descripcion, estado, piso)
        )

    @staticmethod
    def update(room_id, **kwargs):
        if not kwargs:
            return False
        fields = ", ".join(f"{k} = ?" for k in kwargs.keys())
        values = list(kwargs.values())
        values.append(room_id)
        execute(
            f"UPDATE habitaciones SET {fields} WHERE id = ?",
            tuple(values)
        )
        return True

    @staticmethod
    def delete(room_id):
        execute("DELETE FROM habitaciones WHERE id = ?", (room_id,))
        return True

    @staticmethod
    def update_status(room_id, estado):
        return Room.update(room_id, estado=estado)

    @staticmethod
    def get_available(check_in=None, check_out=None):
        """Get rooms available for a date range."""
        if check_in and check_out:
            return query_all(
                """
                SELECT * FROM habitaciones
                WHERE estado = 'disponible'
                AND id NOT IN (
                    SELECT r.habitacion_id FROM reservas r
                    WHERE r.estado != 'cancelada'
                    AND r.fecha_entrada <= ? AND r.fecha_salida >= ?
                )
                ORDER BY numero ASC
                """,
                (check_out, check_in)
            )
        return query_all(
            "SELECT * FROM habitaciones WHERE estado = 'disponible' ORDER BY numero ASC"
        )