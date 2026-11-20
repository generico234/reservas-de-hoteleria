-- ============================================================
-- SISTEMA DE RESERVAS HOTELERAS - Esquema de Base de Datos
-- SQLite
-- ============================================================

PRAGMA foreign_keys = ON;

-- ------------------------------------------------------------
-- Tabla: habitaciones
-- ------------------------------------------------------------
DROP TABLE IF EXISTS habitaciones;
CREATE TABLE habitaciones (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    numero INTEGER NOT NULL UNIQUE,
    tipo TEXT NOT NULL CHECK(tipo IN ('simple', 'doble', 'suite', 'deluxe')),
    capacidad INTEGER NOT NULL DEFAULT 2,
    precio_noche REAL NOT NULL CHECK(precio_noche >= 0),
    descripcion TEXT,
    estado TEXT NOT NULL DEFAULT 'disponible' CHECK(estado IN ('disponible', 'ocupada', 'mantenimiento', 'sucia')),
    piso INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ------------------------------------------------------------
-- Tabla: huespedes
-- ------------------------------------------------------------
DROP TABLE IF EXISTS huespedes;
CREATE TABLE huespedes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL,
    apellido TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    telefono TEXT NOT NULL,
    documento TEXT NOT NULL UNIQUE,
    tipo_documento TEXT DEFAULT 'DNI',
    direccion TEXT,
    ciudad TEXT,
    pais TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ------------------------------------------------------------
-- Tabla: reservas
-- ------------------------------------------------------------
DROP TABLE IF EXISTS reservas;
CREATE TABLE reservas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    huesped_id INTEGER NOT NULL,
    habitacion_id INTEGER NOT NULL,
    fecha_entrada DATE NOT NULL,
    fecha_salida DATE NOT NULL,
    fecha_reserva TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    estado TEXT NOT NULL DEFAULT 'pendiente' CHECK(estado IN ('pendiente', 'confirmada', 'check_in', 'check_out', 'cancelada')),
    precio_total REAL NOT NULL CHECK(precio_total >= 0),
    notas TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (huesped_id) REFERENCES huespedes(id) ON DELETE CASCADE,
    FOREIGN KEY (habitacion_id) REFERENCES habitaciones(id) ON DELETE CASCADE
);

-- ------------------------------------------------------------
-- Tabla: pagos
-- ------------------------------------------------------------
DROP TABLE IF EXISTS pagos;
CREATE TABLE pagos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    reserva_id INTEGER NOT NULL,
    monto REAL NOT NULL CHECK(monto >= 0),
    metodo_pago TEXT NOT NULL CHECK(metodo_pago IN ('efectivo', 'tarjeta', 'transferencia', 'online')),
    estado TEXT NOT NULL DEFAULT 'pendiente' CHECK(estado IN ('pendiente', 'completado', 'reembolsado', 'fallido')),
    fecha_pago TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    referencia TEXT,
    notas TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (reserva_id) REFERENCES reservas(id) ON DELETE CASCADE
);

-- ------------------------------------------------------------
-- Índices para optimizar consultas
-- ------------------------------------------------------------
CREATE INDEX idx_reservas_huesped ON reservas(huesped_id);
CREATE INDEX idx_reservas_habitacion ON reservas(habitacion_id);
CREATE INDEX idx_reservas_fechas ON reservas(fecha_entrada, fecha_salida);
CREATE INDEX idx_reservas_estado ON reservas(estado);
CREATE INDEX idx_pagos_reserva ON pagos(reserva_id);
CREATE INDEX idx_habitaciones_estado ON habitaciones(estado);
CREATE INDEX idx_huespedes_email ON huespedes(email);
CREATE INDEX idx_huespedes_documento ON huespedes(documento);

-- ------------------------------------------------------------
-- Trigger: actualizar updated_at en habitaciones
-- ------------------------------------------------------------
DROP TRIGGER IF EXISTS trg_habitaciones_updated_at;
CREATE TRIGGER trg_habitaciones_updated_at
    AFTER UPDATE ON habitaciones
    FOR EACH ROW
BEGIN
    UPDATE habitaciones SET updated_at = CURRENT_TIMESTAMP WHERE id = OLD.id;
END;

-- ------------------------------------------------------------
-- Trigger: actualizar updated_at en huespedes
-- ------------------------------------------------------------
DROP TRIGGER IF EXISTS trg_huespedes_updated_at;
CREATE TRIGGER trg_huespedes_updated_at
    AFTER UPDATE ON huespedes
    FOR EACH ROW
BEGIN
    UPDATE huespedes SET updated_at = CURRENT_TIMESTAMP WHERE id = OLD.id;
END;

-- ------------------------------------------------------------
-- Trigger: actualizar updated_at en reservas
-- ------------------------------------------------------------
DROP TRIGGER IF EXISTS trg_reservas_updated_at;
CREATE TRIGGER trg_reservas_updated_at
    AFTER UPDATE ON reservas
    FOR EACH ROW
BEGIN
    UPDATE reservas SET updated_at = CURRENT_TIMESTAMP WHERE id = OLD.id;
END;

-- ------------------------------------------------------------
-- Trigger: actualizar updated_at en pagos
-- ------------------------------------------------------------
DROP TRIGGER IF EXISTS trg_pagos_updated_at;
CREATE TRIGGER trg_pagos_updated_at
    AFTER UPDATE ON pagos
    FOR EACH ROW
BEGIN
    UPDATE pagos SET updated_at = CURRENT_TIMESTAMP WHERE id = OLD.id;
END;