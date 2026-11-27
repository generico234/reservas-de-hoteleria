import os
import sys
from datetime import datetime, date
from flask import Flask, render_template, request, jsonify, redirect, url_for, flash, session

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import (
    SECRET_KEY, DEBUG,
    ROOM_STATUS_AVAILABLE, ROOM_STATUS_OCCUPIED, ROOM_STATUS_MAINTENANCE, ROOM_STATUS_DIRTY,
    RESERVATION_STATUS_PENDING, RESERVATION_STATUS_CONFIRMED, RESERVATION_STATUS_CHECKED_IN,
    RESERVATION_STATUS_CHECKED_OUT, RESERVATION_STATUS_CANCELLED,
    PAYMENT_STATUS_PENDING, PAYMENT_STATUS_COMPLETED, PAYMENT_STATUS_REFUNDED, PAYMENT_STATUS_FAILED,
    PAYMENT_METHOD_CASH, PAYMENT_METHOD_CARD, PAYMENT_METHOD_TRANSFER, PAYMENT_METHOD_ONLINE
)
from models.database import get_connection
from models.room import Room
from models.guest import Guest
from models.reservation import Reservation
from models.payment import Payment

app = Flask(__name__)
app.secret_key = SECRET_KEY


# ============================================================
# RUTAS WEB (Vistas HTML)
# ============================================================

@app.route('/')
def index():
    """Dashboard principal con resumen del hotel."""
    rooms = Room.get_all()
    reservations = Reservation.get_all()
    guests = Guest.get_all()
    payments = Payment.get_all()

    total_rooms = len(rooms)
    available_rooms = len([r for r in rooms if r['estado'] == ROOM_STATUS_AVAILABLE])
    occupied_rooms = len([r for r in rooms if r['estado'] == ROOM_STATUS_OCCUPIED])
    maintenance_rooms = len([r for r in rooms if r['estado'] == ROOM_STATUS_MAINTENANCE])
    dirty_rooms = len([r for r in rooms if r['estado'] == ROOM_STATUS_DIRTY])

    total_reservations = len(reservations)
    pending_reservations = len([r for r in reservations if r['estado'] == RESERVATION_STATUS_PENDING])
    confirmed_reservations = len([r for r in reservations if r['estado'] == RESERVATION_STATUS_CONFIRMED])
    checked_in = len([r for r in reservations if r['estado'] == RESERVATION_STATUS_CHECKED_IN])
    checked_out = len([r for r in reservations if r['estado'] == RESERVATION_STATUS_CHECKED_OUT])
    cancelled = len([r for r in reservations if r['estado'] == RESERVATION_STATUS_CANCELLED])

    total_guests = len(guests)
    total_payments = len(payments)
    completed_payments = len([p for p in payments if p['estado'] == PAYMENT_STATUS_COMPLETED])
    pending_payments = len([p for p in payments if p['estado'] == PAYMENT_STATUS_PENDING])

    revenue = sum(p['monto'] for p in payments if p['estado'] == PAYMENT_STATUS_COMPLETED)

    recent_reservations = reservations[:5]
    recent_payments = payments[:5]

    return render_template('index.html',
        total_rooms=total_rooms,
        available_rooms=available_rooms,
        occupied_rooms=occupied_rooms,
        maintenance_rooms=maintenance_rooms,
        dirty_rooms=dirty_rooms,
        total_reservations=total_reservations,
        pending_reservations=pending_reservations,
        confirmed_reservations=confirmed_reservations,
        checked_in=checked_in,
        checked_out=checked_out,
        cancelled=cancelled,
        total_guests=total_guests,
        total_payments=total_payments,
        completed_payments=completed_payments,
        pending_payments=pending_payments,
        revenue=revenue,
        recent_reservations=recent_reservations,
        recent_payments=recent_payments,
        ROOM_STATUS_AVAILABLE=ROOM_STATUS_AVAILABLE,
        ROOM_STATUS_OCCUPIED=ROOM_STATUS_OCCUPIED,
        ROOM_STATUS_MAINTENANCE=ROOM_STATUS_MAINTENANCE,
        ROOM_STATUS_DIRTY=ROOM_STATUS_DIRTY,
        RESERVATION_STATUS_PENDING=RESERVATION_STATUS_PENDING,
        RESERVATION_STATUS_CONFIRMED=RESERVATION_STATUS_CONFIRMED,
        RESERVATION_STATUS_CHECKED_IN=RESERVATION_STATUS_CHECKED_IN,
        RESERVATION_STATUS_CHECKED_OUT=RESERVATION_STATUS_CHECKED_OUT,
        RESERVATION_STATUS_CANCELLED=RESERVATION_STATUS_CANCELLED,
        PAYMENT_STATUS_PENDING=PAYMENT_STATUS_PENDING,
        PAYMENT_STATUS_COMPLETED=PAYMENT_STATUS_COMPLETED,
        PAYMENT_STATUS_REFUNDED=PAYMENT_STATUS_REFUNDED,
        PAYMENT_STATUS_FAILED=PAYMENT_STATUS_FAILED,
    )


@app.route('/habitaciones')
def rooms_list():
    """Lista de habitaciones."""
    rooms = Room.get_all()
    return render_template('rooms.html', rooms=rooms,
        ROOM_STATUS_AVAILABLE=ROOM_STATUS_AVAILABLE,
        ROOM_STATUS_OCCUPIED=ROOM_STATUS_OCCUPIED,
        ROOM_STATUS_MAINTENANCE=ROOM_STATUS_MAINTENANCE,
        ROOM_STATUS_DIRTY=ROOM_STATUS_DIRTY)


@app.route('/habitaciones/nueva', methods=['GET', 'POST'])
def room_create():
    """Crear nueva habitación."""
    if request.method == 'POST':
        numero = request.form.get('numero', type=int)
        tipo = request.form.get('tipo')
        capacidad = request.form.get('capacidad', type=int)
        precio_noche = request.form.get('precio_noche', type=float)
        descripcion = request.form.get('descripcion')
        estado = request.form.get('estado', ROOM_STATUS_AVAILABLE)
        piso = request.form.get('piso', type=int)

        if not all([numero, tipo, capacidad, precio_noche]):
            flash('Todos los campos obligatorios deben completarse', 'error')
            return render_template('room_form.html', room=None,
                ROOM_STATUS_AVAILABLE=ROOM_STATUS_AVAILABLE,
                ROOM_STATUS_OCCUPIED=ROOM_STATUS_OCCUPIED,
                ROOM_STATUS_MAINTENANCE=ROOM_STATUS_MAINTENANCE,
                ROOM_STATUS_DIRTY=ROOM_STATUS_DIRTY)

        try:
            Room.create(numero, tipo, capacidad, precio_noche, descripcion, estado, piso)
            flash('Habitación creada exitosamente', 'success')
            return redirect(url_for('rooms_list'))
        except Exception as e:
            flash(f'Error al crear habitación: {str(e)}', 'error')

    return render_template('room_form.html', room=None,
        ROOM_STATUS_AVAILABLE=ROOM_STATUS_AVAILABLE,
        ROOM_STATUS_OCCUPIED=ROOM_STATUS_OCCUPIED,
        ROOM_STATUS_MAINTENANCE=ROOM_STATUS_MAINTENANCE,
        ROOM_STATUS_DIRTY=ROOM_STATUS_DIRTY)


@app.route('/habitaciones/editar/<int:room_id>', methods=['GET', 'POST'])
def room_edit(room_id):
    """Editar habitación existente."""
    room = Room.get_by_id(room_id)
    if not room:
        flash('Habitación no encontrada', 'error')
        return redirect(url_for('rooms_list'))

    if request.method == 'POST':
        numero = request.form.get('numero', type=int)
        tipo = request.form.get('tipo')
        capacidad = request.form.get('capacidad', type=int)
        precio_noche = request.form.get('precio_noche', type=float)
        descripcion = request.form.get('descripcion')
        estado = request.form.get('estado')
        piso = request.form.get('piso', type=int)

        if not all([numero, tipo, capacidad, precio_noche, estado]):
            flash('Todos los campos obligatorios deben completarse', 'error')
            return render_template('room_form.html', room=room,
                ROOM_STATUS_AVAILABLE=ROOM_STATUS_AVAILABLE,
                ROOM_STATUS_OCCUPIED=ROOM_STATUS_OCCUPIED,
                ROOM_STATUS_MAINTENANCE=ROOM_STATUS_MAINTENANCE,
                ROOM_STATUS_DIRTY=ROOM_STATUS_DIRTY)

        try:
            Room.update(room_id,
                numero=numero, tipo=tipo, capacidad=capacidad,
                precio_noche=precio_noche, descripcion=descripcion,
                estado=estado, piso=piso)
            flash('Habitación actualizada exitosamente', 'success')
            return redirect(url_for('rooms_list'))
        except Exception as e:
            flash(f'Error al actualizar habitación: {str(e)}', 'error')

    return render_template('room_form.html', room=room,
        ROOM_STATUS_AVAILABLE=ROOM_STATUS_AVAILABLE,
        ROOM_STATUS_OCCUPIED=ROOM_STATUS_OCCUPIED,
        ROOM_STATUS_MAINTENANCE=ROOM_STATUS_MAINTENANCE,
        ROOM_STATUS_DIRTY=ROOM_STATUS_DIRTY)


@app.route('/habitaciones/eliminar/<int:room_id>', methods=['POST'])
def room_delete(room_id):
    """Eliminar habitación."""
    try:
        Room.delete(room_id)
        flash('Habitación eliminada exitosamente', 'success')
    except Exception as e:
        flash(f'Error al eliminar habitación: {str(e)}', 'error')
    return redirect(url_for('rooms_list'))


@app.route('/habitaciones/estado/<int:room_id>', methods=['POST'])
def room_status(room_id):
    """Cambiar estado de habitación."""
    data = request.get_json() or request.form
    estado = data.get('estado')
    if estado not in (ROOM_STATUS_AVAILABLE, ROOM_STATUS_OCCUPIED, ROOM_STATUS_MAINTENANCE, ROOM_STATUS_DIRTY):
        return jsonify({'error': 'Estado inválido'}), 400
    Room.update_status(room_id, estado)
    return jsonify({'success': True, 'message': 'Estado actualizado'})


# ============================================================
# HUÉSPEDES
# ============================================================

@app.route('/huespedes')
def guests_list():
    """Lista de huéspedes."""
    guests = Guest.get_all()
    return render_template('guests.html', guests=guests)


@app.route('/huespedes/nuevo', methods=['GET', 'POST'])
def guest_create():
    """Crear nuevo huésped."""
    if request.method == 'POST':
        nombre = request.form.get('nombre')
        apellido = request.form.get('apellido')
        email = request.form.get('email')
        telefono = request.form.get('telefono')
        documento = request.form.get('documento')
        tipo_documento = request.form.get('tipo_documento', 'DNI')
        direccion = request.form.get('direccion')
        ciudad = request.form.get('ciudad')
        pais = request.form.get('pais')

        if not all([nombre, apellido, email, telefono, documento]):
            flash('Todos los campos obligatorios deben completarse', 'error')
            return render_template('guest_form.html', guest=None)

        if Guest.get_by_email(email):
            flash('Ya existe un huésped con ese email', 'error')
            return render_template('guest_form.html', guest=None)

        if Guest.get_by_document(documento):
            flash('Ya existe un huésped con ese documento', 'error')
            return render_template('guest_form.html', guest=None)

        try:
            Guest.create(nombre, apellido, email, telefono, documento, tipo_documento,
                         direccion, ciudad, pais)
            flash('Huésped creado exitosamente', 'success')
            return redirect(url_for('guests_list'))
        except Exception as e:
            flash(f'Error al crear huésped: {str(e)}', 'error')

    return render_template('guest_form.html', guest=None)


@app.route('/huespedes/editar/<int:guest_id>', methods=['GET', 'POST'])
def guest_edit(guest_id):
    """Editar huésped existente."""
    guest = Guest.get_by_id(guest_id)
    if not guest:
        flash('Huésped no encontrado', 'error')
        return redirect(url_for('guests_list'))

    if request.method == 'POST':
        nombre = request.form.get('nombre')
        apellido = request.form.get('apellido')
        email = request.form.get('email')
        telefono = request.form.get('telefono')
        documento = request.form.get('documento')
        tipo_documento = request.form.get('tipo_documento', 'DNI')
        direccion = request.form.get('direccion')
        ciudad = request.form.get('ciudad')
        pais = request.form.get('pais')

        if not all([nombre, apellido, email, telefono, documento]):
            flash('Todos los campos obligatorios deben completarse', 'error')
            return render_template('guest_form.html', guest=guest)

        existing_email = Guest.get_by_email(email)
        if existing_email and existing_email['id'] != guest_id:
            flash('Ya existe un huésped con ese email', 'error')
            return render_template('guest_form.html', guest=guest)

        existing_doc = Guest.get_by_document(documento)
        if existing_doc and existing_doc['id'] != guest_id:
            flash('Ya existe un huésped con ese documento', 'error')
            return render_template('guest_form.html', guest=guest)

        try:
            Guest.update(guest_id, nombre=nombre, apellido=apellido, email=email,
                         telefono=telefono, documento=documento, tipo_documento=tipo_documento,
                         direccion=direccion, ciudad=ciudad, pais=pais)
            flash('Huésped actualizado exitosamente', 'success')
            return redirect(url_for('guests_list'))
        except Exception as e:
            flash(f'Error al actualizar huésped: {str(e)}', 'error')

    return render_template('guest_form.html', guest=guest)


@app.route('/huespedes/eliminar/<int:guest_id>', methods=['POST'])
def guest_delete(guest_id):
    """Eliminar huésped."""
    try:
        Guest.delete(guest_id)
        flash('Huésped eliminado exitosamente', 'success')
    except Exception as e:
        flash(f'Error al eliminar huésped: {str(e)}', 'error')
    return redirect(url_for('guests_list'))


# ============================================================
# RESERVAS
# ============================================================

@app.route('/reservas')
def reservations_list():
    """Lista de reservas."""
    reservations = Reservation.get_all()
    return render_template('reservations.html', reservations=reservations,
        RESERVATION_STATUS_PENDING=RESERVATION_STATUS_PENDING,
        RESERVATION_STATUS_CONFIRMED=RESERVATION_STATUS_CONFIRMED,
        RESERVATION_STATUS_CHECKED_IN=RESERVATION_STATUS_CHECKED_IN,
        RESERVATION_STATUS_CHECKED_OUT=RESERVATION_STATUS_CHECKED_OUT,
        RESERVATION_STATUS_CANCELLED=RESERVATION_STATUS_CANCELLED)


@app.route('/reservas/nueva', methods=['GET', 'POST'])
def reservation_create():
    """Crear nueva reserva."""
    rooms = Room.get_all()
    guests = Guest.get_all()

    if request.method == 'POST':
        huesped_id = request.form.get('huesped_id', type=int)
        habitacion_id = request.form.get('habitacion_id', type=int)
        fecha_entrada = request.form.get('fecha_entrada')
        fecha_salida = request.form.get('fecha_salida')
        precio_total = request.form.get('precio_total', type=float)
        estado = request.form.get('estado', RESERVATION_STATUS_PENDING)
        notas = request.form.get('notas')

        if not all([huesped_id, habitacion_id, fecha_entrada, fecha_salida, precio_total]):
            flash('Todos los campos obligatorios deben completarse', 'error')
            return render_template('reservation_form.html', reservation=None,
                rooms=rooms, guests=guests,
                RESERVATION_STATUS_PENDING=RESERVATION_STATUS_PENDING,
                RESERVATION_STATUS_CONFIRMED=RESERVATION_STATUS_CONFIRMED,
                RESERVATION_STATUS_CHECKED_IN=RESERVATION_STATUS_CHECKED_IN,
                RESERVATION_STATUS_CHECKED_OUT=RESERVATION_STATUS_CHECKED_OUT,
                RESERVATION_STATUS_CANCELLED=RESERVATION_STATUS_CANCELLED)

        # Validar solapamiento
        if Reservation.check_overlap(habitacion_id, fecha_entrada, fecha_salida):
            flash('La habitación ya tiene una reserva en esas fechas', 'error')
            return render_template('reservation_form.html', reservation=None,
                rooms=rooms, guests=guests,
                RESERVATION_STATUS_PENDING=RESERVATION_STATUS_PENDING,
                RESERVATION_STATUS_CONFIRMED=RESERVATION_STATUS_CONFIRMED,
                RESERVATION_STATUS_CHECKED_IN=RESERVATION_STATUS_CHECKED_IN,
                RESERVATION_STATUS_CHECKED_OUT=RESERVATION_STATUS_CHECKED_OUT,
                RESERVATION_STATUS_CANCELLED=RESERVATION_STATUS_CANCELLED)

        try:
            Reservation.create(huesped_id, habitacion_id, fecha_entrada, fecha_salida,
                               precio_total, estado, notas)
            flash('Reserva creada exitosamente', 'success')
            return redirect(url_for('reservations_list'))
        except Exception as e:
            flash(f'Error al crear reserva: {str(e)}', 'error')

    return render_template('reservation_form.html', reservation=None,
        rooms=rooms, guests=guests,
        RESERVATION_STATUS_PENDING=RESERVATION_STATUS_PENDING,
        RESERVATION_STATUS_CONFIRMED=RESERVATION_STATUS_CONFIRMED,
        RESERVATION_STATUS_CHECKED_IN=RESERVATION_STATUS_CHECKED_IN,
        RESERVATION_STATUS_CHECKED_OUT=RESERVATION_STATUS_CHECKED_OUT,
        RESERVATION_STATUS_CANCELLED=RESERVATION_STATUS_CANCELLED)


@app.route('/reservas/editar/<int:reservation_id>', methods=['GET', 'POST'])
def reservation_edit(reservation_id):
    """Editar reserva existente."""
    reservation = Reservation.get_by_id(reservation_id)
    if not reservation:
        flash('Reserva no encontrada', 'error')
        return redirect(url_for('reservations_list'))

    rooms = Room.get_all()
    guests = Guest.get_all()

    if request.method == 'POST':
        huesped_id = request.form.get('huesped_id', type=int)
        habitacion_id = request.form.get('habitacion_id', type=int)
        fecha_entrada = request.form.get('fecha_entrada')
        fecha_salida = request.form.get('fecha_salida')
        precio_total = request.form.get('precio_total', type=float)
        estado = request.form.get('estado')
        notas = request.form.get('notas')

        if not all([huesped_id, habitacion_id, fecha_entrada, fecha_salida, precio_total, estado]):
            flash('Todos los campos obligatorios deben completarse', 'error')
            return render_template('reservation_form.html', reservation=reservation,
                rooms=rooms, guests=guests,
                RESERVATION_STATUS_PENDING=RESERVATION_STATUS_PENDING,
                RESERVATION_STATUS_CONFIRMED=RESERVATION_STATUS_CONFIRMED,
                RESERVATION_STATUS_CHECKED_IN=RESERVATION_STATUS_CHECKED_IN,
                RESERVATION_STATUS_CHECKED_OUT=RESERVATION_STATUS_CHECKED_OUT,
                RESERVATION_STATUS_CANCELLED=RESERVATION_STATUS_CANCELLED)

        if Reservation.check_overlap(habitacion_id, fecha_entrada, fecha_salida,
                                     exclude_id=reservation_id):
            flash('La habitación ya tiene una reserva en esas fechas', 'error')
            return render_template('reservation_form.html', reservation=reservation,
                rooms=rooms, guests=guests,
                RESERVATION_STATUS_PENDING=RESERVATION_STATUS_PENDING,
                RESERVATION_STATUS_CONFIRMED=RESERVATION_STATUS_CONFIRMED,
                RESERVATION_STATUS_CHECKED_IN=RESERVATION_STATUS_CHECKED_IN,
                RESERVATION_STATUS_CHECKED_OUT=RESERVATION_STATUS_CHECKED_OUT,
                RESERVATION_STATUS_CANCELLED=RESERVATION_STATUS_CANCELLED)

        try:
            Reservation.update(reservation_id, huesped_id=huesped_id, habitacion_id=habitacion_id,
                               fecha_entrada=fecha_entrada, fecha_salida=fecha_salida,
                               precio_total=precio_total, estado=estado, notas=notas)
            flash('Reserva actualizada exitosamente', 'success')
            return redirect(url_for('reservations_list'))
        except Exception as e:
            flash(f'Error al actualizar reserva: {str(e)}', 'error')

    return render_template('reservation_form.html', reservation=reservation,
        rooms=rooms, guests=guests,
        RESERVATION_STATUS_PENDING=RESERVATION_STATUS_PENDING,
        RESERVATION_STATUS_CONFIRMED=RESERVATION_STATUS_CONFIRMED,
        RESERVATION_STATUS_CHECKED_IN=RESERVATION_STATUS_CHECKED_IN,
        RESERVATION_STATUS_CHECKED_OUT=RESERVATION_STATUS_CHECKED_OUT,
        RESERVATION_STATUS_CANCELLED=RESERVATION_STATUS_CANCELLED)


@app.route('/reservas/eliminar/<int:reservation_id>', methods=['POST'])
def reservation_delete(reservation_id):
    """Eliminar reserva."""
    try:
        Reservation.delete(reservation_id)
        flash('Reserva eliminada exitosamente', 'success')
    except Exception as e:
        flash(f'Error al eliminar reserva: {str(e)}', 'error')
    return redirect(url_for('reservations_list'))


@app.route('/reservas/checkin/<int:reservation_id>', methods=['POST'])
def reservation_checkin(reservation_id):
    """Hacer check-in de una reserva."""
    reservation = Reservation.get_by_id(reservation_id)
    if not reservation:
        flash('Reserva no encontrada', 'error')
        return redirect(url_for('reservations_list'))

    if reservation['estado'] != RESERVATION_STATUS_CONFIRMED:
        flash('Solo se puede hacer check-in a reservas confirmadas', 'error')
        return redirect(url_for('reservations_list'))

    try:
        Reservation.update(reservation_id, estado=RESERVATION_STATUS_CHECKED_IN)
        Room.update_status(reservation['habitacion_id'], ROOM_STATUS_OCCUPIED)
        flash('Check-in realizado exitosamente', 'success')
    except Exception as e:
        flash(f'Error al hacer check-in: {str(e)}', 'error')
    return redirect(url_for('reservations_list'))


@app.route('/reservas/checkout/<int:reservation_id>', methods=['POST'])
def reservation_checkout(reservation_id):
    """Hacer check-out de una reserva."""
    reservation = Reservation.get_by_id(reservation_id)
    if not reservation:
        flash('Reserva no encontrada', 'error')
        return redirect(url_for('reservations_list'))

    if reservation['estado'] != RESERVATION_STATUS_CHECKED_IN:
        flash('Solo se puede hacer check-out a reservas en check-in', 'error')
        return redirect(url_for('reservations_list'))

    try:
        Reservation.update(reservation_id, estado=RESERVATION_STATUS_CHECKED_OUT)
        Room.update_status(reservation['habitacion_id'], ROOM_STATUS_DIRTY)
        flash('Check-out realizado exitosamente', 'success')
    except Exception as e:
        flash(f'Error al hacer check-out: {str(e)}', 'error')
    return redirect(url_for('reservations_list'))


@app.route('/reservas/cancelar/<int:reservation_id>', methods=['POST'])
def reservation_cancel(reservation_id):
    """Cancelar una reserva."""
    reservation = Reservation.get_by_id(reservation_id)
    if not reservation:
        flash('Reserva no encontrada', 'error')
        return redirect(url_for('reservations_list'))

    if reservation['estado'] in (RESERVATION_STATUS_CHECKED_OUT, RESERVATION_STATUS_CANCELLED):
        flash('No se puede cancelar esta reserva', 'error')
        return redirect(url_for('reservations_list'))

    try:
        Reservation.update(reservation_id, estado=RESERVATION_STATUS_CANCELLED)
        Room.update_status(reservation['habitacion_id'], ROOM_STATUS_AVAILABLE)
        flash('Reserva cancelada exitosamente', 'success')
    except Exception as e:
        flash(f'Error al cancelar reserva: {str(e)}', 'error')
    return redirect(url_for('reservations_list'))


# ============================================================
# PAGOS
# ============================================================

@app.route('/pagos')
def payments_list():
    """Lista de pagos."""
    payments = Payment.get_all()
    return render_template('payments.html', payments=payments,
        PAYMENT_STATUS_PENDING=PAYMENT_STATUS_PENDING,
        PAYMENT_STATUS_COMPLETED=PAYMENT_STATUS_COMPLETED,
        PAYMENT_STATUS_REFUNDED=PAYMENT_STATUS_REFUNDED,
        PAYMENT_STATUS_FAILED=PAYMENT_STATUS_FAILED,
        PAYMENT_METHOD_CASH=PAYMENT_METHOD_CASH,
        PAYMENT_METHOD_CARD=PAYMENT_METHOD_CARD,
        PAYMENT_METHOD_TRANSFER=PAYMENT_METHOD_TRANSFER,
        PAYMENT_METHOD_ONLINE=PAYMENT_METHOD_ONLINE)


@app.route('/pagos/nuevo', methods=['GET', 'POST'])
def payment_create():
    """Crear nuevo pago."""
    reservations = Reservation.get_all()

    if request.method == 'POST':
        reserva_id = request.form.get('reserva_id', type=int)
        monto = request.form.get('monto', type=float)
        metodo_pago = request.form.get('metodo_pago')
        estado = request.form.get('estado', PAYMENT_STATUS_PENDING)
        referencia = request.form.get('referencia')
        notas = request.form.get('notas')

        if not all([reserva_id, monto, metodo_pago]):
            flash('Todos los campos obligatorios deben completarse', 'error')
            return render_template('payment_form.html', payment=None,
                reservations=reservations,
                PAYMENT_STATUS_PENDING=PAYMENT_STATUS_PENDING,
                PAYMENT_STATUS_COMPLETED=PAYMENT_STATUS_COMPLETED,
                PAYMENT_STATUS_REFUNDED=PAYMENT_STATUS_REFUNDED,
                PAYMENT_STATUS_FAILED=PAYMENT_STATUS_FAILED,
                PAYMENT_METHOD_CASH=PAYMENT_METHOD_CASH,
                PAYMENT_METHOD_CARD=PAYMENT_METHOD_CARD,
                PAYMENT_METHOD_TRANSFER=PAYMENT_METHOD_TRANSFER,
                PAYMENT_METHOD_ONLINE=PAYMENT_METHOD_ONLINE)

        try:
            Payment.create(reserva_id, monto, metodo_pago, estado, referencia, notas)
            flash('Pago creado exitosamente', 'success')
            return redirect(url_for('payments_list'))
        except Exception as e:
            flash(f'Error al crear pago: {str(e)}', 'error')

    return render_template('payment_form.html', payment=None,
        reservations=reservations,
        PAYMENT_STATUS_PENDING=PAYMENT_STATUS_PENDING,
        PAYMENT_STATUS_COMPLETED=PAYMENT_STATUS_COMPLETED,
        PAYMENT_STATUS_REFUNDED=PAYMENT_STATUS_REFUNDED,
        PAYMENT_STATUS_FAILED=PAYMENT_STATUS_FAILED,
        PAYMENT_METHOD_CASH=PAYMENT_METHOD_CASH,
        PAYMENT_METHOD_CARD=PAYMENT_METHOD_CARD,
        PAYMENT_METHOD_TRANSFER=PAYMENT_METHOD_TRANSFER,
        PAYMENT_METHOD_ONLINE=PAYMENT_METHOD_ONLINE)


@app.route('/pagos/editar/<int:payment_id>', methods=['GET', 'POST'])
def payment_edit(payment_id):
    """Editar pago existente."""
    payment = Payment.get_by_id(payment_id)
    if not payment:
        flash('Pago no encontrado', 'error')
        return redirect(url_for('payments_list'))

    reservations = Reservation.get_all()

    if request.method == 'POST':
        reserva_id = request.form.get('reserva_id', type=int)
        monto = request.form.get('monto', type=float)
        metodo_pago = request.form.get('metodo_pago')
        estado = request.form.get('estado')
        referencia = request.form.get('referencia')
        notas = request.form.get('notas')

        if not all([reserva_id, monto, metodo_pago, estado]):
            flash('Todos los campos obligatorios deben completarse', 'error')
            return render_template('payment_form.html', payment=payment,
                reservations=reservations,
                PAYMENT_STATUS_PENDING=PAYMENT_STATUS_PENDING,
                PAYMENT_STATUS_COMPLETED=PAYMENT_STATUS_COMPLETED,
                PAYMENT_STATUS_REFUNDED=PAYMENT_STATUS_REFUNDED,
                PAYMENT_STATUS_FAILED=PAYMENT_STATUS_FAILED,
                PAYMENT_METHOD_CASH=PAYMENT_METHOD_CASH,
                PAYMENT_METHOD_CARD=PAYMENT_METHOD_CARD,
                PAYMENT_METHOD_TRANSFER=PAYMENT_METHOD_TRANSFER,
                PAYMENT_METHOD_ONLINE=PAYMENT_METHOD_ONLINE)

        try:
            Payment.update(payment_id, reserva_id=reserva_id, monto=monto,
                           metodo_pago=metodo_pago, estado=estado,
                           referencia=referencia, notas=notas)
            flash('Pago actualizado exitosamente', 'success')
            return redirect(url_for('payments_list'))
        except Exception as e:
            flash(f'Error al actualizar pago: {str(e)}', 'error')

    return render_template('payment_form.html', payment=payment,
        reservations=reservations,
        PAYMENT_STATUS_PENDING=PAYMENT_STATUS_PENDING,
        PAYMENT_STATUS_COMPLETED=PAYMENT_STATUS_COMPLETED,
        PAYMENT_STATUS_REFUNDED=PAYMENT_STATUS_REFUNDED,
        PAYMENT_STATUS_FAILED=PAYMENT_STATUS_FAILED,
        PAYMENT_METHOD_CASH=PAYMENT_METHOD_CASH,
        PAYMENT_METHOD_CARD=PAYMENT_METHOD_CARD,
        PAYMENT_METHOD_TRANSFER=PAYMENT_METHOD_TRANSFER,
        PAYMENT_METHOD_ONLINE=PAYMENT_METHOD_ONLINE)


@app.route('/pagos/eliminar/<int:payment_id>', methods=['POST'])
def payment_delete(payment_id):
    """Eliminar pago."""
    try:
        Payment.delete(payment_id)
        flash('Pago eliminado exitosamente', 'success')
    except Exception as e:
        flash(f'Error al eliminar pago: {str(e)}', 'error')
    return redirect(url_for('payments_list'))


# ============================================================
# API REST (para uso AJAX / frontend dinámico)
# ============================================================

@app.route('/api/rooms')
def api_rooms():
    return jsonify(Room.get_all())


@app.route('/api/rooms/<int:room_id>')
def api_room_detail(room_id):
    room = Room.get_by_id(room_id)
    if not room:
        return jsonify({'error': 'Room not found'}), 404
    return jsonify(room)


@app.route('/api/rooms/available')
def api_available_rooms():
    check_in = request.args.get('check_in')
    check_out = request.args.get('check_out')
    rooms = Room.get_available(check_in, check_out)
    return jsonify(rooms)


@app.route('/api/guests')
def api_guests():
    return jsonify(Guest.get_all())


@app.route('/api/guests/<int:guest_id>')
def api_guest_detail(guest_id):
    guest = Guest.get_by_id(guest_id)
    if not guest:
        return jsonify({'error': 'Guest not found'}), 404
    return jsonify(guest)


@app.route('/api/reservations')
def api_reservations():
    return jsonify(Reservation.get_all())


@app.route('/api/reservations/<int:reservation_id>')
def api_reservation_detail(reservation_id):
    reservation = Reservation.get_by_id(reservation_id)
    if not reservation:
        return jsonify({'error': 'Reservation not found'}), 404
    return jsonify(reservation)


@app.route('/api/reservations/check-overlap', methods=['POST'])
def api_check_overlap():
    data = request.get_json()
    habitacion_id = data.get('habitacion_id')
    fecha_entrada = data.get('fecha_entrada')
    fecha_salida = data.get('fecha_salida')
    exclude_id = data.get('exclude_id')

    if not all([habitacion_id, fecha_entrada, fecha_salida]):
        return jsonify({'error': 'Missing parameters'}), 400

    overlap = Reservation.check_overlap(habitacion_id, fecha_entrada, fecha_salida, exclude_id)
    return jsonify({'overlap': overlap})


@app.route('/api/payments')
def api_payments():
    return jsonify(Payment.get_all())


@app.route('/api/payments/<int:payment_id>')
def api_payment_detail(payment_id):
    payment = Payment.get_by_id(payment_id)
    if not payment:
        return jsonify({'error': 'Payment not found'}), 404
    return jsonify(payment)


@app.route('/api/dashboard/stats')
def api_dashboard_stats():
    rooms = Room.get_all()
    reservations = Reservation.get_all()
    guests = Guest.get_all()
    payments = Payment.get_all()

    return jsonify({
        'total_rooms': len(rooms),
        'available_rooms': len([r for r in rooms if r['estado'] == ROOM_STATUS_AVAILABLE]),
        'occupied_rooms': len([r for r in rooms if r['estado'] == ROOM_STATUS_OCCUPIED]),
        'total_reservations': len(reservations),
        'pending_reservations': len([r for r in reservations if r['estado'] == RESERVATION_STATUS_PENDING]),
        'checked_in': len([r for r in reservations if r['estado'] == RESERVATION_STATUS_CHECKED_IN]),
        'total_guests': len(guests),
        'total_payments': len(payments),
        'revenue': sum(p['monto'] for p in payments if p['estado'] == PAYMENT_STATUS_COMPLETED),
    })


# ============================================================
# PANEL DE ADMINISTRACIÓN
# ============================================================

@app.route('/admin')
def admin():
    """Panel de administración con vista general."""
    rooms = Room.get_all()
    reservations = Reservation.get_all()
    guests = Guest.get_all()
    payments = Payment.get_all()

    return render_template('admin.html',
        rooms=rooms,
        reservations=reservations,
        guests=guests,
        payments=payments,
        ROOM_STATUS_AVAILABLE=ROOM_STATUS_AVAILABLE,
        ROOM_STATUS_OCCUPIED=ROOM_STATUS_OCCUPIED,
        ROOM_STATUS_MAINTENANCE=ROOM_STATUS_MAINTENANCE,
        ROOM_STATUS_DIRTY=ROOM_STATUS_DIRTY,
        RESERVATION_STATUS_PENDING=RESERVATION_STATUS_PENDING,
        RESERVATION_STATUS_CONFIRMED=RESERVATION_STATUS_CONFIRMED,
        RESERVATION_STATUS_CHECKED_IN=RESERVATION_STATUS_CHECKED_IN,
        RESERVATION_STATUS_CHECKED_OUT=RESERVATION_STATUS_CHECKED_OUT,
        RESERVATION_STATUS_CANCELLED=RESERVATION_STATUS_CANCELLED,
        PAYMENT_STATUS_PENDING=PAYMENT_STATUS_PENDING,
        PAYMENT_STATUS_COMPLETED=PAYMENT_STATUS_COMPLETED,
        PAYMENT_STATUS_REFUNDED=PAYMENT_STATUS_REFUNDED,
        PAYMENT_STATUS_FAILED=PAYMENT_STATUS_FAILED,
    )


# ============================================================
# INICIALIZACIÓN
# ============================================================

def create_app():
    """Factory para crear la aplicación Flask."""
    db_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'database')
    if not os.path.exists(db_dir):
        os.makedirs(db_dir)
    return app


if __name__ == '__main__':
    # Inicializar base de datos si no existe
    from database.init_db import init_database
    db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'database', 'hotel.db')
    if not os.path.exists(db_path):
        init_database()
    app.run(debug=DEBUG, host='0.0.0.0', port=5000)