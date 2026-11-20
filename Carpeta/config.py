import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATABASE_PATH = os.path.join(BASE_DIR, 'database', 'hotel.db')
SCHEMA_PATH = os.path.join(BASE_DIR, 'database', 'schema.sql')

SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
DEBUG = True

# Room statuses
ROOM_STATUS_AVAILABLE = 'disponible'
ROOM_STATUS_OCCUPIED = 'ocupada'
ROOM_STATUS_MAINTENANCE = 'mantenimiento'
ROOM_STATUS_DIRTY = 'sucia'

# Reservation statuses
RESERVATION_STATUS_PENDING = 'pendiente'
RESERVATION_STATUS_CONFIRMED = 'confirmada'
RESERVATION_STATUS_CHECKED_IN = 'check_in'
RESERVATION_STATUS_CHECKED_OUT = 'check_out'
RESERVATION_STATUS_CANCELLED = 'cancelada'

# Payment statuses
PAYMENT_STATUS_PENDING = 'pendiente'
PAYMENT_STATUS_COMPLETED = 'completado'
PAYMENT_STATUS_REFUNDED = 'reembolsado'
PAYMENT_STATUS_FAILED = 'fallido'

# Payment methods
PAYMENT_METHOD_CASH = 'efectivo'
PAYMENT_METHOD_CARD = 'tarjeta'
PAYMENT_METHOD_TRANSFER = 'transferencia'
PAYMENT_METHOD_ONLINE = 'online'