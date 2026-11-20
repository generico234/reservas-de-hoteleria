from models.database import query_all, query_one, execute


class Payment:
    """Model for pagos table."""

    @staticmethod
    def get_all():
        return query_all(
            """
            SELECT p.*, r.id as reserva_id, h.nombre as huesped_nombre,
                   h.apellido as huesped_apellido, hab.numero as habitacion_numero
            FROM pagos p
            JOIN reservas r ON p.reserva_id = r.id
            JOIN huespedes h ON r.huesped_id = h.id
            JOIN habitaciones hab ON r.habitacion_id = hab.id
            ORDER BY p.fecha_pago DESC
            """
        )

    @staticmethod
    def get_by_id(payment_id):
        return query_one(
            """
            SELECT p.*, r.id as reserva_id, h.nombre as huesped_nombre,
                   h.apellido as huesped_apellido
            FROM pagos p
            JOIN reservas r ON p.reserva_id = r.id
            JOIN huespedes h ON r.huesped_id = h.id
            WHERE p.id = ?
            """,
            (payment_id,)
        )

    @staticmethod
    def get_by_reservation(reserva_id):
        return query_all(
            "SELECT * FROM pagos WHERE reserva_id = ? ORDER BY fecha_pago DESC",
            (reserva_id,)
        )

    @staticmethod
    def create(reserva_id, monto, metodo_pago, estado='pendiente', referencia=None, notas=None):
        return execute(
            "INSERT INTO pagos (reserva_id, monto, metodo_pago, estado, referencia, notas) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (reserva_id, monto, metodo_pago, estado, referencia, notas)
        )

    @staticmethod
    def update(payment_id, **kwargs):
        if not kwargs:
            return False
        fields = ", ".join(f"{k} = ?" for k in kwargs.keys())
        values = list(kwargs.values())
        values.append(payment_id)
        execute(
            f"UPDATE pagos SET {fields} WHERE id = ?",
            tuple(values)
        )
        return True

    @staticmethod
    def delete(payment_id):
        execute("DELETE FROM pagos WHERE id = ?", (payment_id,))
        return True

    @staticmethod
    def get_total_by_reservation(reserva_id):
        row = query_one(
            "SELECT COALESCE(SUM(monto), 0) as total FROM pagos WHERE reserva_id = ? AND estado = 'completado'",
            (reserva_id,)
        )
        return row['total'] if row else 0