from models.database import query_all, query_one, execute


class Guest:
    """Model for huespedes table."""

    @staticmethod
    def get_all():
        return query_all(
            "SELECT * FROM huespedes ORDER BY apellido ASC, nombre ASC"
        )

    @staticmethod
    def get_by_id(guest_id):
        return query_one(
            "SELECT * FROM huespedes WHERE id = ?", (guest_id,)
        )

    @staticmethod
    def get_by_email(email):
        return query_one(
            "SELECT * FROM huespedes WHERE email = ?", (email,)
        )

    @staticmethod
    def get_by_document(documento):
        return query_one(
            "SELECT * FROM huespedes WHERE documento = ?", (documento,)
        )

    @staticmethod
    def create(nombre, apellido, email, telefono, documento, tipo_documento='DNI',
               direccion=None, ciudad=None, pais=None):
        return execute(
            "INSERT INTO huespedes (nombre, apellido, email, telefono, documento, tipo_documento, direccion, ciudad, pais) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (nombre, apellido, email, telefono, documento, tipo_documento, direccion, ciudad, pais)
        )

    @staticmethod
    def update(guest_id, **kwargs):
        if not kwargs:
            return False
        fields = ", ".join(f"{k} = ?" for k in kwargs.keys())
        values = list(kwargs.values())
        values.append(guest_id)
        execute(
            f"UPDATE huespedes SET {fields} WHERE id = ?",
            tuple(values)
        )
        return True

    @staticmethod
    def delete(guest_id):
        execute("DELETE FROM huespedes WHERE id = ?", (guest_id,))
        return True

    @staticmethod
    def search(term):
        like = f"%{term}%"
        return query_all(
            """
            SELECT * FROM huespedes
            WHERE nombre LIKE ? OR apellido LIKE ? OR email LIKE ?
            OR documento LIKE ? OR telefono LIKE ?
            ORDER BY apellido ASC, nombre ASC
            """,
            (like, like, like, like, like)
        )