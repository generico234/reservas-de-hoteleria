import os
import sys
import tkinter as tk
from tkinter import ttk, messagebox

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import (
    ROOM_STATUS_AVAILABLE, ROOM_STATUS_OCCUPIED, ROOM_STATUS_MAINTENANCE, ROOM_STATUS_DIRTY,
    RESERVATION_STATUS_PENDING, RESERVATION_STATUS_CONFIRMED, RESERVATION_STATUS_CHECKED_IN,
    RESERVATION_STATUS_CHECKED_OUT, RESERVATION_STATUS_CANCELLED,
    PAYMENT_STATUS_PENDING, PAYMENT_STATUS_COMPLETED, PAYMENT_STATUS_REFUNDED, PAYMENT_STATUS_FAILED,
    PAYMENT_METHOD_CASH, PAYMENT_METHOD_CARD, PAYMENT_METHOD_TRANSFER, PAYMENT_METHOD_ONLINE,
    DATABASE_PATH
)
from models.room import Room
from models.guest import Guest
from models.reservation import Reservation
from models.payment import Payment


class HotelApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Sistema de Reservas Hoteleras")
        self.root.geometry("1200x700")
        self.root.minsize(900, 600)
        self._init_database_if_needed()
        self._setup_styles()
        self.main_container = ttk.Frame(self.root)
        self.main_container.pack(fill=tk.BOTH, expand=True)
        self._build_sidebar()
        self.content = ttk.Frame(self.main_container)
        self.content.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        self.status_var = tk.StringVar(value="Listo")
        self.status_bar = ttk.Label(self.root, textvariable=self.status_var,
                                    relief=tk.SUNKEN, anchor=tk.W, padding=(5, 2))
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        self.show_dashboard()

    def _init_database_if_needed(self):
        if not os.path.exists(DATABASE_PATH):
            from database.init_db import init_database
            init_database()
            self.status_var.set("Base de datos inicializada")

    def _setup_styles(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("Sidebar.TFrame", background="#2c3e50")
        style.configure("Sidebar.TButton",
                        background="#34495e", foreground="white",
                        borderwidth=0, focusthickness=0, padding=10,
                        font=("Segoe UI", 10))
        style.map("Sidebar.TButton",
                  background=[("active", "#4a6278")])
        style.configure("Title.TLabel", font=("Segoe UI", 16, "bold"), foreground="#2c3e50")
        style.configure("Subtitle.TLabel", font=("Segoe UI", 11), foreground="#7f8c8d")
        style.configure("Card.TFrame", background="#ecf0f1", relief=tk.RAISED, borderwidth=1)
        style.configure("CardValue.TLabel", font=("Segoe UI", 20, "bold"),
                        background="#ecf0f1", foreground="#2c3e50")
        style.configure("CardLabel.TLabel", font=("Segoe UI", 9),
                        background="#ecf0f1", foreground="#7f8c8d")

    def _build_sidebar(self):
        self.sidebar = ttk.Frame(self.main_container, style="Sidebar.TFrame", width=200)
        self.sidebar.pack(side=tk.LEFT, fill=tk.Y)
        self.sidebar.pack_propagate(False)
        title_frame = ttk.Frame(self.sidebar, style="Sidebar.TFrame")
        title_frame.pack(fill=tk.X, pady=(20, 30), padx=15)
        ttk.Label(title_frame, text="HotelSys", font=("Segoe UI", 16, "bold"),
                  foreground="white", background="#2c3e50").pack(anchor=tk.W)
        ttk.Label(title_frame, text="Reservas", font=("Segoe UI", 10),
                  foreground="#bdc3c7", background="#2c3e50").pack(anchor=tk.W)
        nav_items = [
            ("Dashboard", self.show_dashboard),
            ("Habitaciones", self.show_rooms),
            ("Huéspedes", self.show_guests),
            ("Reservas", self.show_reservations),
            ("Pagos", self.show_payments),
            ("Administración", self.show_admin),
        ]
        for text, command in nav_items:
            btn = ttk.Button(self.sidebar, text=text, command=command, style="Sidebar.TButton")
            btn.pack(fill=tk.X, padx=15, pady=2)
        ttk.Separator(self.sidebar, orient=tk.HORIZONTAL).pack(fill=tk.X, padx=15, pady=20)
        ttk.Button(self.sidebar, text="Salir", command=self.root.quit,
                   style="Sidebar.TButton").pack(fill=tk.X, padx=15, pady=2)

    def _clear_content(self):
        for widget in self.content.winfo_children():
            widget.destroy()

    def _section_header(self, title, subtitle=None):
        frame = ttk.Frame(self.content)
        frame.pack(fill=tk.X, padx=20, pady=(20, 10))
        ttk.Label(frame, text=title, style="Title.TLabel").pack(anchor=tk.W)
        if subtitle:
            ttk.Label(frame, text=subtitle, style="Subtitle.TLabel").pack(anchor=tk.W)
        ttk.Separator(self.content, orient=tk.HORIZONTAL).pack(fill=tk.X, padx=20, pady=(0, 10))
        return frame

    def _status_message(self, message, type_="info"):
        self.status_var.set(message)
        colors = {
            "info": "#3498db",
            "success": "#27ae60",
            "warning": "#f39c12",
            "error": "#e74c3c",
        }
        self.status_bar.configure(foreground=colors.get(type_, "#3498db"))

    # ------------------------------------------------------------------
    # Dashboard
    # ------------------------------------------------------------------
    def show_dashboard(self):
        self._clear_content()
        self._section_header("Dashboard", "Resumen general del hotel")

        rooms = Room.get_all()
        reservations = Reservation.get_all()
        guests = Guest.get_all()
        payments = Payment.get_all()

        stats = [
            ("Habitaciones totales", len(rooms), "#3498db"),
            ("Disponibles", len([r for r in rooms if r["estado"] == ROOM_STATUS_AVAILABLE]), "#27ae60"),
            ("Ocupadas", len([r for r in rooms if r["estado"] == ROOM_STATUS_OCCUPIED]), "#e74c3c"),
            ("Mantenimiento", len([r for r in rooms if r["estado"] == ROOM_STATUS_MAINTENANCE]), "#f39c12"),
            ("Reservas totales", len(reservations), "#9b59b6"),
            ("Pendientes", len([r for r in reservations if r["estado"] == RESERVATION_STATUS_PENDING]), "#f39c12"),
            ("Check-in", len([r for r in reservations if r["estado"] == RESERVATION_STATUS_CHECKED_IN]), "#2ecc71"),
            ("Huéspedes", len(guests), "#16a085"),
            ("Pagos totales", len(payments), "#34495e"),
            ("Ingresos", f"${sum(p['monto'] for p in payments if p['estado'] == PAYMENT_STATUS_COMPLETED):.2f}", "#27ae60"),
        ]

        grid = ttk.Frame(self.content)
        grid.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        for i, (label, value, color) in enumerate(stats):
            card = ttk.Frame(grid, style="Card.TFrame")
            card.grid(row=i // 5, column=i % 5, padx=8, pady=8, sticky="nsew")
            grid.columnconfigure(i % 5, weight=1)
            grid.rowconfigure(i // 5, weight=1)
            ttk.Label(card, text=label, style="CardLabel.TLabel").pack(pady=(15, 5), padx=15)
            ttk.Label(card, text=value, style="CardValue.TLabel", foreground=color).pack(pady=(0, 15), padx=15)

        recent_frame = ttk.LabelFrame(self.content, text="Reservas recientes", padding=10)
        recent_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        columns = ("id", "huesped", "habitacion", "entrada", "salida", "estado")
        self.tree_recent = ttk.Treeview(recent_frame, columns=columns, show="headings", height=8)
        self.tree_recent.heading("id", text="ID")
        self.tree_recent.heading("huesped", text="Huésped")
        self.tree_recent.heading("habitacion", text="Habitación")
        self.tree_recent.heading("entrada", text="Entrada")
        self.tree_recent.heading("salida", text="Salida")
        self.tree_recent.heading("estado", text="Estado")
        self.tree_recent.column("id", width=40)
        self.tree_recent.column("huesped", width=150)
        self.tree_recent.column("habitacion", width=100)
        self.tree_recent.column("entrada", width=100)
        self.tree_recent.column("salida", width=100)
        self.tree_recent.column("estado", width=120)

        for r in reservations[:10]:
            self.tree_recent.insert("", tk.END, values=(
                r["id"],
                f"{r['huesped_nombre']} {r['huesped_apellido']}",
                r["habitacion_numero"],
                r["fecha_entrada"],
                r["fecha_salida"],
                r["estado"],
            ))

        vsb = ttk.Scrollbar(recent_frame, orient=tk.VERTICAL, command=self.tree_recent.yview)
        self.tree_recent.configure(yscroll=vsb.set)
        self.tree_recent.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        vsb.pack(side=tk.RIGHT, fill=tk.Y)

        self._status_message("Dashboard cargado")

    # ------------------------------------------------------------------
    # Habitaciones
    # ------------------------------------------------------------------
    def show_rooms(self):
        self._clear_content()
        self._section_header("Habitaciones", "Gestión de habitaciones del hotel")

        toolbar = ttk.Frame(self.content)
        toolbar.pack(fill=tk.X, padx=20, pady=(0, 10))

        ttk.Button(toolbar, text="Nueva habitación", command=self._room_form).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(toolbar, text="Editar", command=self._room_edit_selected).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(toolbar, text="Eliminar", command=self._room_delete_selected).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(toolbar, text="Cambiar estado", command=self._room_status_selected).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(toolbar, text="Actualizar", command=self.show_rooms).pack(side=tk.RIGHT)

        table_frame = ttk.Frame(self.content)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        columns = ("id", "numero", "tipo", "capacidad", "precio", "piso", "estado", "descripcion")
        self.tree_rooms = ttk.Treeview(table_frame, columns=columns, show="headings")
        headers = {
            "id": "ID", "numero": "Número", "tipo": "Tipo", "capacidad": "Capacidad",
            "precio": "Precio/noche", "piso": "Piso", "estado": "Estado", "descripcion": "Descripción",
        }
        widths = {"id": 40, "numero": 70, "tipo": 90, "capacidad": 80, "precio": 100,
                  "piso": 60, "estado": 110, "descripcion": 250}
        for col in columns:
            self.tree_rooms.heading(col, text=headers[col])
            self.tree_rooms.column(col, width=widths.get(col, 100), anchor=tk.W if col in ("tipo", "descripcion") else tk.CENTER)

        self._load_rooms_table()

        vsb = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree_rooms.yview)
        self.tree_rooms.configure(yscroll=vsb.set)
        self.tree_rooms.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        vsb.pack(side=tk.RIGHT, fill=tk.Y)

        self._status_message(f"{len(Room.get_all())} habitaciones cargadas")

    def _load_rooms_table(self):
        if hasattr(self, "tree_rooms"):
            for item in self.tree_rooms.get_children():
                self.tree_rooms.delete(item)
            for r in Room.get_all():
                self.tree_rooms.insert("", tk.END, values=(
                    r["id"], r["numero"], r["tipo"], r["capacidad"],
                    f"${r['precio_noche']:.2f}", r["piso"] or "-",
                    r["estado"], r["descripcion"] or "",
                ))

    def _room_form(self, room=None):
        self._entity_form(
            title="Nueva habitación" if room is None else "Editar habitación",
            fields=[
                ("Número", "numero", "entry", str(room["numero"]) if room else ""),
                ("Tipo", "tipo", "combobox", room["tipo"] if room else "simple",
                 ["simple", "doble", "suite", "deluxe"]),
                ("Capacidad", "capacidad", "entry", str(room["capacidad"]) if room else ""),
                ("Precio/noche", "precio_noche", "entry", str(room["precio_noche"]) if room else ""),
                ("Piso", "piso", "entry", str(room["piso"]) if room else ""),
                ("Estado", "estado", "combobox", room["estado"] if room else ROOM_STATUS_AVAILABLE,
                 [ROOM_STATUS_AVAILABLE, ROOM_STATUS_OCCUPIED, ROOM_STATUS_MAINTENANCE, ROOM_STATUS_DIRTY]),
                ("Descripción", "descripcion", "entry", room["descripcion"] or "" if room else ""),
            ],
            save_callback=lambda values: self._save_room(room, values),
        )

    def _save_room(self, room, values):
        try:
            numero = int(values["numero"])
            tipo = values["tipo"]
            capacidad = int(values["capacidad"])
            precio = float(values["precio_noche"])
            piso = int(values["piso"]) if values["piso"] else None
            descripcion = values["descripcion"] or None
            estado = values["estado"]

            if not all([numero, tipo, capacidad, precio]):
                messagebox.showerror("Error", "Todos los campos obligatorios deben completarse")
                return

            if room:
                Room.update(room["id"], numero=numero, tipo=tipo, capacidad=capacidad,
                            precio_noche=precio, descripcion=descripcion, estado=estado, piso=piso)
                messagebox.showinfo("Éxito", "Habitación actualizada exitosamente")
            else:
                Room.create(numero, tipo, capacidad, precio, descripcion, estado, piso)
                messagebox.showinfo("Éxito", "Habitación creada exitosamente")

            self.show_rooms()
        except ValueError:
            messagebox.showerror("Error", "Valores numéricos inválidos")
        except Exception as e:
            messagebox.showerror("Error", f"Error al guardar habitación: {e}")

    # ------------------------------------------------------------------
    # Huéspedes
    # ------------------------------------------------------------------
    def show_guests(self):
        self._clear_content()
        self._section_header("Huéspedes", "Gestión de huéspedes")

        toolbar = ttk.Frame(self.content)
        toolbar.pack(fill=tk.X, padx=20, pady=(0, 10))

        ttk.Button(toolbar, text="Nuevo huésped", command=self._guest_form).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(toolbar, text="Editar", command=self._guest_edit_selected).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(toolbar, text="Eliminar", command=self._guest_delete_selected).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(toolbar, text="Actualizar", command=self.show_guests).pack(side=tk.RIGHT)

        search_frame = ttk.Frame(self.content)
        search_frame.pack(fill=tk.X, padx=20, pady=(0, 10))
        ttk.Label(search_frame, text="Buscar:").pack(side=tk.LEFT)
        self.guest_search_var = tk.StringVar()
        search_entry = ttk.Entry(search_frame, textvariable=self.guest_search_var, width=30)
        search_entry.pack(side=tk.LEFT, padx=5)
        ttk.Button(search_frame, text="Buscar", command=self._search_guests).pack(side=tk.LEFT)

        table_frame = ttk.Frame(self.content)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        columns = ("id", "nombre", "apellido", "email", "telefono", "documento", "ciudad", "pais")
        self.tree_guests = ttk.Treeview(table_frame, columns=columns, show="headings")
        headers = {
            "id": "ID", "nombre": "Nombre", "apellido": "Apellido", "email": "Email",
            "telefono": "Teléfono", "documento": "Documento", "ciudad": "Ciudad", "pais": "País",
        }
        widths = {"id": 40, "nombre": 120, "apellido": 120, "email": 160,
                  "telefono": 100, "documento": 100, "ciudad": 110, "pais": 100}
        for col in columns:
            self.tree_guests.heading(col, text=headers[col])
            self.tree_guests.column(col, width=widths.get(col, 100), anchor=tk.W)

        self._load_guests_table()

        vsb = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree_guests.yview)
        self.tree_guests.configure(yscroll=vsb.set)
        self.tree_guests.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        vsb.pack(side=tk.RIGHT, fill=tk.Y)

        self._status_message(f"{len(Guest.get_all())} huéspedes cargados")

    def _load_guests_table(self, guests=None):
        if hasattr(self, "tree_guests"):
            for item in self.tree_guests.get_children():
                self.tree_guests.delete(item)
            data = guests if guests is not None else Guest.get_all()
            for g in data:
                self.tree_guests.insert("", tk.END, values=(
                    g["id"], g["nombre"], g["apellido"], g["email"],
                    g["telefono"], g["documento"], g["ciudad"] or "", g["pais"] or "",
                ))

    def _search_guests(self):
        term = self.guest_search_var.get().strip()
        if not term:
            self._load_guests_table()
            return
        results = Guest.search(term)
        self._load_guests_table(results)
        self._status_message(f"{len(results)} huéspedes encontrados")

    def _guest_form(self, guest=None):
        self._entity_form(
            title="Nuevo huésped" if guest is None else "Editar huésped",
            fields=[
                ("Nombre", "nombre", "entry", guest["nombre"] if guest else ""),
                ("Apellido", "apellido", "entry", guest["apellido"] if guest else ""),
                ("Email", "email", "entry", guest["email"] if guest else ""),
                ("Teléfono", "telefono", "entry", guest["telefono"] if guest else ""),
                ("Documento", "documento", "entry", guest["documento"] if guest else ""),
                ("Tipo documento", "tipo_documento", "combobox",
                 guest["tipo_documento"] if guest else "DNI", ["DNI", "Pasaporte", "CE"]),
                ("Dirección", "direccion", "entry", guest["direccion"] or "" if guest else ""),
                ("Ciudad", "ciudad", "entry", guest["ciudad"] or "" if guest else ""),
                ("País", "pais", "entry", guest["pais"] or "" if guest else ""),
            ],
            save_callback=lambda values: self._save_guest(guest, values),
        )

    def _save_guest(self, guest, values):
        try:
            nombre = values["nombre"]
            apellido = values["apellido"]
            email = values["email"]
            telefono = values["telefono"]
            documento = values["documento"]

            if not all([nombre, apellido, email, telefono, documento]):
                messagebox.showerror("Error", "Todos los campos obligatorios deben completarse")
                return

            if guest:
                existing_email = Guest.get_by_email(email)
                if existing_email and existing_email["id"] != guest["id"]:
                    messagebox.showerror("Error", "Ya existe un huésped con ese email")
                    return
                existing_doc = Guest.get_by_document(documento)
                if existing_doc and existing_doc["id"] != guest["id"]:
                    messagebox.showerror("Error", "Ya existe un huésped con ese documento")
                    return
                Guest.update(guest["id"], nombre=nombre, apellido=apellido, email=email,
                             telefono=telefono, documento=documento,
                             tipo_documento=values["tipo_documento"],
                             direccion=values["direccion"] or None,
                             ciudad=values["ciudad"] or None,
                             pais=values["pais"] or None)
                messagebox.showinfo("Éxito", "Huésped actualizado exitosamente")
            else:
                if Guest.get_by_email(email):
                    messagebox.showerror("Error", "Ya existe un huésped con ese email")
                    return
                if Guest.get_by_document(documento):
                    messagebox.showerror("Error", "Ya existe un huésped con ese documento")
                    return
                Guest.create(nombre, apellido, email, telefono, documento,
                             values["tipo_documento"],
                             values["direccion"] or None,
                             values["ciudad"] or None,
                             values["pais"] or None)
                messagebox.showinfo("Éxito", "Huésped creado exitosamente")

            self.show_guests()
        except Exception as e:
            messagebox.showerror("Error", f"Error al guardar huésped: {e}")

    def _guest_edit_selected(self):
        selected = self.tree_guests.selection()
        if not selected:
            messagebox.showwarning("Advertencia", "Seleccione un huésped")
            return
        item = self.tree_guests.item(selected[0])
        guest_id = item["values"][0]
        guest = Guest.get_by_id(guest_id)
        self._guest_form(guest)

    def _guest_delete_selected(self):
        selected = self.tree_guests.selection()
        if not selected:
            messagebox.showwarning("Advertencia", "Seleccione un huésped")
            return
        if not messagebox.askyesno("Confirmar", "¿Está seguro de eliminar este huésped?"):
            return
        item = self.tree_guests.item(selected[0])
        guest_id = item["values"][0]
        try:
            Guest.delete(guest_id)
            messagebox.showinfo("Éxito", "Huésped eliminado")
            self.show_guests()
        except Exception as e:
            messagebox.showerror("Error", f"No se puede eliminar: {e}")

    # ------------------------------------------------------------------
    # Reservas
    # ------------------------------------------------------------------
    def show_reservations(self):
        self._clear_content()
        self._section_header("Reservas", "Gestión de reservas")

        toolbar = ttk.Frame(self.content)
        toolbar.pack(fill=tk.X, padx=20, pady=(0, 10))

        ttk.Button(toolbar, text="Nueva reserva", command=self._reservation_form).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(toolbar, text="Editar", command=self._reservation_edit_selected).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(toolbar, text="Eliminar", command=self._reservation_delete_selected).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(toolbar, text="Check-in", command=self._reservation_checkin_selected).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(toolbar, text="Check-out", command=self._reservation_checkout_selected).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(toolbar, text="Cancelar", command=self._reservation_cancel_selected).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(toolbar, text="Actualizar", command=self.show_reservations).pack(side=tk.RIGHT)

        table_frame = ttk.Frame(self.content)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        columns = ("id", "huesped", "habitacion", "entrada", "salida", "estado", "precio")
        self.tree_reservations = ttk.Treeview(table_frame, columns=columns, show="headings")
        headers = {
            "id": "ID", "huesped": "Huésped", "habitacion": "Habitación",
            "entrada": "Entrada", "salida": "Salida", "estado": "Estado", "precio": "Precio",
        }
        widths = {"id": 40, "huesped": 150, "habitacion": 100, "entrada": 100,
                  "salida": 100, "estado": 110, "precio": 100}
        for col in columns:
            self.tree_reservations.heading(col, text=headers[col])
            self.tree_reservations.column(col, width=widths.get(col, 100), anchor=tk.W if col == "huesped" else tk.CENTER)

        self._load_reservations_table()

        vsb = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree_reservations.yview)
        self.tree_reservations.configure(yscroll=vsb.set)
        self.tree_reservations.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        vsb.pack(side=tk.RIGHT, fill=tk.Y)

        self._status_message(f"{len(Reservation.get_all())} reservas cargadas")

    def _load_reservations_table(self):
        if hasattr(self, "tree_reservations"):
            for item in self.tree_reservations.get_children():
                self.tree_reservations.delete(item)
            for r in Reservation.get_all():
                self.tree_reservations.insert("", tk.END, values=(
                    r["id"],
                    f"{r['huesped_nombre']} {r['huesped_apellido']}",
                    r["habitacion_numero"],
                    r["fecha_entrada"],
                    r["fecha_salida"],
                    r["estado"],
                    f"${r['precio_total']:.2f}",
                ))

    def _reservation_form(self, reservation=None):
        rooms = Room.get_all()
        guests = Guest.get_all()

        dialog = tk.Toplevel(self.root)
        dialog.title("Nueva reserva" if reservation is None else "Editar reserva")
        dialog.geometry("500x650")
        dialog.transient(self.root)
        dialog.grab_set()

        form = ttk.Frame(dialog, padding=20)
        form.pack(fill=tk.BOTH, expand=True)

        fields = {}

        ttk.Label(form, text="Huésped *:").grid(row=0, column=0, sticky=tk.W, pady=5)
        guest_cb = ttk.Combobox(form, state="readonly", width=40)
        guest_cb["values"] = [f"{g['id']} - {g['nombre']} {g['apellido']}" for g in guests]
        guest_cb.grid(row=0, column=1, sticky=tk.W, pady=5)
        fields["guest_cb"] = (guest_cb, guests)

        ttk.Label(form, text="Habitación *:").grid(row=1, column=0, sticky=tk.W, pady=5)
        room_cb = ttk.Combobox(form, state="readonly", width=40)
        room_cb["values"] = [f"{r['id']} - {r['numero']} ({r['tipo']})" for r in rooms]
        room_cb.grid(row=1, column=1, sticky=tk.W, pady=5)
        fields["room_cb"] = (room_cb, rooms)

        ttk.Label(form, text="Fecha entrada * (YYYY-MM-DD):").grid(row=2, column=0, sticky=tk.W, pady=5)
        entry_in = ttk.Entry(form, width=40)
        entry_in.grid(row=2, column=1, sticky=tk.W, pady=5)
        fields["fecha_entrada"] = entry_in

        ttk.Label(form, text="Fecha salida * (YYYY-MM-DD):").grid(row=3, column=0, sticky=tk.W, pady=5)
        entry_out = ttk.Entry(form, width=40)
        entry_out.grid(row=3, column=1, sticky=tk.W, pady=5)
        fields["fecha_salida"] = entry_out

        ttk.Label(form, text="Precio total *:").grid(row=4, column=0, sticky=tk.W, pady=5)
        entry_price = ttk.Entry(form, width=40)
        entry_price.grid(row=4, column=1, sticky=tk.W, pady=5)
        fields["precio_total"] = entry_price

        ttk.Label(form, text="Estado *:").grid(row=5, column=0, sticky=tk.W, pady=5)
        status_cb = ttk.Combobox(form, state="readonly", width=40)
        status_cb["values"] = [
            RESERVATION_STATUS_PENDING, RESERVATION_STATUS_CONFIRMED,
            RESERVATION_STATUS_CHECKED_IN, RESERVATION_STATUS_CHECKED_OUT,
            RESERVATION_STATUS_CANCELLED,
        ]
        status_cb.grid(row=5, column=1, sticky=tk.W, pady=5)
        fields["estado"] = status_cb

        ttk.Label(form, text="Notas:").grid(row=6, column=0, sticky=tk.W, pady=5)
        txt_notas = tk.Text(form, width=40, height=4)
        txt_notas.grid(row=6, column=1, sticky=tk.W, pady=5)
        fields["notas"] = txt_notas

        if reservation:
            guest_cb.set(f"{reservation['huesped_id']} - {reservation['huesped_nombre']} {reservation['huesped_apellido']}")
            room_cb.set(f"{reservation['habitacion_id']} - {reservation['habitacion_numero']} ({reservation['habitacion_tipo']})")
            entry_in.insert(0, reservation["fecha_entrada"])
            entry_out.insert(0, reservation["fecha_salida"])
            entry_price.insert(0, str(reservation["precio_total"]))
            status_cb.set(reservation["estado"])
            txt_notas.insert("1.0", reservation["notas"] or "")

        def save():
            try:
                guest_sel = guest_cb.get()
                room_sel = room_cb.get()
                fecha_entrada = entry_in.get().strip()
                fecha_salida = entry_out.get().strip()
                precio_total = entry_price.get().strip()
                estado = status_cb.get()
                notas = txt_notas.get("1.0", tk.END).strip()

                if not all([guest_sel, room_sel, fecha_entrada, fecha_salida, precio_total, estado]):
                    messagebox.showerror("Error", "Todos los campos obligatorios deben completarse")
                    return

                huesped_id = int(guest_sel.split(" - ")[0])
                habitacion_id = int(room_sel.split(" - ")[0])
                precio_total = float(precio_total)

                if reservation:
                    if Reservation.check_overlap(habitacion_id, fecha_entrada, fecha_salida, exclude_id=reservation["id"]):
                        messagebox.showerror("Error", "La habitación ya tiene una reserva en esas fechas")
                        return
                    Reservation.update(reservation["id"], huesped_id=huesped_id, habitacion_id=habitacion_id,
                                       fecha_entrada=fecha_entrada, fecha_salida=fecha_salida,
                                       precio_total=precio_total, estado=estado, notas=notas)
                    messagebox.showinfo("Éxito", "Reserva actualizada exitosamente")
                else:
                    if Reservation.check_overlap(habitacion_id, fecha_entrada, fecha_salida):
                        messagebox.showerror("Error", "La habitación ya tiene una reserva en esas fechas")
                        return
                    Reservation.create(huesped_id, habitacion_id, fecha_entrada, fecha_salida,
                                       precio_total, estado, notas)
                    messagebox.showinfo("Éxito", "Reserva creada exitosamente")

                dialog.destroy()
                self.show_reservations()
            except ValueError:
                messagebox.showerror("Error", "Valores numéricos inválidos")
            except Exception as e:
                messagebox.showerror("Error", f"Error al guardar reserva: {e}")

        btn_frame = ttk.Frame(form)
        btn_frame.grid(row=7, column=0, columnspan=2, pady=20)
        ttk.Button(btn_frame, text="Guardar", command=save).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Cancelar", command=dialog.destroy).pack(side=tk.LEFT, padx=5)

    def _reservation_edit_selected(self):
        selected = self.tree_reservations.selection()
        if not selected:
            messagebox.showwarning("Advertencia", "Seleccione una reserva")
            return
        item = self.tree_reservations.item(selected[0])
        reservation_id = item["values"][0]
        reservation = Reservation.get_by_id(reservation_id)
        self._reservation_form(reservation)

    def _reservation_delete_selected(self):
        selected = self.tree_reservations.selection()
        if not selected:
            messagebox.showwarning("Advertencia", "Seleccione una reserva")
            return
        if not messagebox.askyesno("Confirmar", "¿Está seguro de eliminar esta reserva?"):
            return
        item = self.tree_reservations.item(selected[0])
        reservation_id = item["values"][0]
        try:
            Reservation.delete(reservation_id)
            messagebox.showinfo("Éxito", "Reserva eliminada")
            self.show_reservations()
        except Exception as e:
            messagebox.showerror("Error", f"No se puede eliminar: {e}")

    def _reservation_checkin_selected(self):
        self._reservation_change_state("check_in")

    def _reservation_checkout_selected(self):
        self._reservation_change_state("check_out")

    def _reservation_cancel_selected(self):
        self._reservation_change_state("cancel")

    def _reservation_change_state(self, action):
        selected = self.tree_reservations.selection()
        if not selected:
            messagebox.showwarning("Advertencia", "Seleccione una reserva")
            return
        item = self.tree_reservations.item(selected[0])
        reservation_id = item["values"][0]
        reservation = Reservation.get_by_id(reservation_id)

        try:
            if action == "check_in":
                if reservation["estado"] != RESERVATION_STATUS_CONFIRMED:
                    messagebox.showerror("Error", "Solo se puede hacer check-in a reservas confirmadas")
                    return
                Reservation.update(reservation_id, estado=RESERVATION_STATUS_CHECKED_IN)
                Room.update_status(reservation["habitacion_id"], ROOM_STATUS_OCCUPIED)
                messagebox.showinfo("Éxito", "Check-in realizado exitosamente")
            elif action == "check_out":
                if reservation["estado"] != RESERVATION_STATUS_CHECKED_IN:
                    messagebox.showerror("Error", "Solo se puede hacer check-out a reservas en check-in")
                    return
                Reservation.update(reservation_id, estado=RESERVATION_STATUS_CHECKED_OUT)
                Room.update_status(reservation["habitacion_id"], ROOM_STATUS_DIRTY)
                messagebox.showinfo("Éxito", "Check-out realizado exitosamente")
            elif action == "cancel":
                if reservation["estado"] in (RESERVATION_STATUS_CHECKED_OUT, RESERVATION_STATUS_CANCELLED):
                    messagebox.showerror("Error", "No se puede cancelar esta reserva")
                    return
                Reservation.update(reservation_id, estado=RESERVATION_STATUS_CANCELLED)
                Room.update_status(reservation["habitacion_id"], ROOM_STATUS_AVAILABLE)
                messagebox.showinfo("Éxito", "Reserva cancelada exitosamente")

            self.show_reservations()
        except Exception as e:
            messagebox.showerror("Error", f"Error: {e}")

    # ------------------------------------------------------------------
    # Pagos
    # ------------------------------------------------------------------
    def show_payments(self):
        self._clear_content()
        self._section_header("Pagos", "Gestión de pagos")

        toolbar = ttk.Frame(self.content)
        toolbar.pack(fill=tk.X, padx=20, pady=(0, 10))

        ttk.Button(toolbar, text="Nuevo pago", command=self._payment_form).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(toolbar, text="Editar", command=self._payment_edit_selected).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(toolbar, text="Eliminar", command=self._payment_delete_selected).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(toolbar, text="Actualizar", command=self.show_payments).pack(side=tk.RIGHT)

        table_frame = ttk.Frame(self.content)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        columns = ("id", "reserva", "huesped", "habitacion", "monto", "metodo", "estado", "fecha")
        self.tree_payments = ttk.Treeview(table_frame, columns=columns, show="headings")
        headers = {
            "id": "ID", "reserva": "Reserva", "huesped": "Huésped",
            "habitacion": "Habitación", "monto": "Monto", "metodo": "Método",
            "estado": "Estado", "fecha": "Fecha",
        }
        widths = {"id": 40, "reserva": 70, "huesped": 140, "habitacion": 100,
                  "monto": 90, "metodo": 100, "estado": 100, "fecha": 150}
        for col in columns:
            self.tree_payments.heading(col, text=headers[col])
            self.tree_payments.column(col, width=widths.get(col, 100), anchor=tk.W if col in ("huesped", "metodo") else tk.CENTER)

        self._load_payments_table()

        vsb = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree_payments.yview)
        self.tree_payments.configure(yscroll=vsb.set)
        self.tree_payments.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        vsb.pack(side=tk.RIGHT, fill=tk.Y)

        self._status_message(f"{len(Payment.get_all())} pagos cargados")

    def _load_payments_table(self):
        if hasattr(self, "tree_payments"):
            for item in self.tree_payments.get_children():
                self.tree_payments.delete(item)
            for p in Payment.get_all():
                self.tree_payments.insert("", tk.END, values=(
                    p["id"], p["reserva_id"],
                    f"{p['huesped_nombre']} {p['huesped_apellido']}",
                    p["habitacion_numero"],
                    f"${p['monto']:.2f}",
                    p["metodo_pago"],
                    p["estado"],
                    p["fecha_pago"],
                ))

    def _payment_form(self, payment=None):
        reservations = Reservation.get_all()

        dialog = tk.Toplevel(self.root)
        dialog.title("Nuevo pago" if payment is None else "Editar pago")
        dialog.geometry("500x550")
        dialog.transient(self.root)
        dialog.grab_set()

        form = ttk.Frame(dialog, padding=20)
        form.pack(fill=tk.BOTH, expand=True)

        ttk.Label(form, text="Reserva *:").grid(row=0, column=0, sticky=tk.W, pady=5)
        res_cb = ttk.Combobox(form, state="readonly", width=40)
        res_cb["values"] = [f"{r['id']} - {r['huesped_nombre']} {r['huesped_apellido']} (Hab. {r['habitacion_numero']})" for r in reservations]
        res_cb.grid(row=0, column=1, sticky=tk.W, pady=5)

        ttk.Label(form, text="Monto *:").grid(row=1, column=0, sticky=tk.W, pady=5)
        entry_monto = ttk.Entry(form, width=40)
        entry_monto.grid(row=1, column=1, sticky=tk.W, pady=5)

        ttk.Label(form, text="Método de pago *:").grid(row=2, column=0, sticky=tk.W, pady=5)
        metodo_cb = ttk.Combobox(form, state="readonly", width=40)
        metodo_cb["values"] = [PAYMENT_METHOD_CASH, PAYMENT_METHOD_CARD, PAYMENT_METHOD_TRANSFER, PAYMENT_METHOD_ONLINE]
        metodo_cb.grid(row=2, column=1, sticky=tk.W, pady=5)

        ttk.Label(form, text="Estado *:").grid(row=3, column=0, sticky=tk.W, pady=5)
        estado_cb = ttk.Combobox(form, state="readonly", width=40)
        estado_cb["values"] = [PAYMENT_STATUS_PENDING, PAYMENT_STATUS_COMPLETED, PAYMENT_STATUS_REFUNDED, PAYMENT_STATUS_FAILED]
        estado_cb.grid(row=3, column=1, sticky=tk.W, pady=5)

        ttk.Label(form, text="Referencia:").grid(row=4, column=0, sticky=tk.W, pady=5)
        entry_ref = ttk.Entry(form, width=40)
        entry_ref.grid(row=4, column=1, sticky=tk.W, pady=5)

        ttk.Label(form, text="Notas:").grid(row=5, column=0, sticky=tk.W, pady=5)
        txt_notas = tk.Text(form, width=40, height=4)
        txt_notas.grid(row=5, column=1, sticky=tk.W, pady=5)

        if payment:
            res_cb.set(f"{payment['reserva_id']} - {payment['huesped_nombre']} {payment['huesped_apellido']} (Hab. {payment['habitacion_numero']})")
            entry_monto.insert(0, str(payment["monto"]))
            metodo_cb.set(payment["metodo_pago"])
            estado_cb.set(payment["estado"])
            entry_ref.insert(0, payment["referencia"] or "")
            txt_notas.insert("1.0", payment["notas"] or "")

        def save():
            try:
                res_sel = res_cb.get()
                monto = entry_monto.get().strip()
                metodo = metodo_cb.get()
                estado = estado_cb.get()
                referencia = entry_ref.get().strip()
                notas = txt_notas.get("1.0", tk.END).strip()

                if not all([res_sel, monto, metodo, estado]):
                    messagebox.showerror("Error", "Todos los campos obligatorios deben completarse")
                    return

                reserva_id = int(res_sel.split(" - ")[0])
                monto = float(monto)

                if payment:
                    Payment.update(payment["id"], reserva_id=reserva_id, monto=monto,
                                   metodo_pago=metodo, estado=estado,
                                   referencia=referencia or None, notas=notas or None)
                    messagebox.showinfo("Éxito", "Pago actualizado exitosamente")
                else:
                    Payment.create(reserva_id, monto, metodo, estado, referencia or None, notas or None)
                    messagebox.showinfo("Éxito", "Pago creado exitosamente")

                dialog.destroy()
                self.show_payments()
            except ValueError:
                messagebox.showerror("Error", "Valores numéricos inválidos")
            except Exception as e:
                messagebox.showerror("Error", f"Error al guardar pago: {e}")

        btn_frame = ttk.Frame(form)
        btn_frame.grid(row=6, column=0, columnspan=2, pady=20)
        ttk.Button(btn_frame, text="Guardar", command=save).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Cancelar", command=dialog.destroy).pack(side=tk.LEFT, padx=5)

    def _payment_edit_selected(self):
        selected = self.tree_payments.selection()
        if not selected:
            messagebox.showwarning("Advertencia", "Seleccione un pago")
            return
        item = self.tree_payments.item(selected[0])
        payment_id = item["values"][0]
        payment = Payment.get_by_id(payment_id)
        self._payment_form(payment)

    def _payment_delete_selected(self):
        selected = self.tree_payments.selection()
        if not selected:
            messagebox.showwarning("Advertencia", "Seleccione un pago")
            return
        if not messagebox.askyesno("Confirmar", "¿Está seguro de eliminar este pago?"):
            return
        item = self.tree_payments.item(selected[0])
        payment_id = item["values"][0]
        try:
            Payment.delete(payment_id)
            messagebox.showinfo("Éxito", "Pago eliminado")
            self.show_payments()
        except Exception as e:
            messagebox.showerror("Error", f"No se puede eliminar: {e}")

    # ------------------------------------------------------------------
    # Administración
    # ------------------------------------------------------------------
    def show_admin(self):
        self._clear_content()
        self._section_header("Administración", "Panel de control general")

        rooms = Room.get_all()
        reservations = Reservation.get_all()
        guests = Guest.get_all()
        payments = Payment.get_all()

        summary = ttk.Frame(self.content)
        summary.pack(fill=tk.X, padx=20, pady=10)

        cards = [
            ("Habitaciones", len(rooms)),
            ("Reservas", len(reservations)),
            ("Huéspedes", len(guests)),
            ("Pagos", len(payments)),
            ("Ingresos", f"${sum(p['monto'] for p in payments if p['estado'] == PAYMENT_STATUS_COMPLETED):.2f}"),
        ]
        for i, (label, value) in enumerate(cards):
            card = ttk.Frame(summary, style="Card.TFrame")
            card.grid(row=0, column=i, padx=8, pady=8, sticky="nsew")
            summary.columnconfigure(i, weight=1)
            ttk.Label(card, text=label, style="CardLabel.TLabel").pack(pady=(15, 5), padx=15)
            ttk.Label(card, text=value, style="CardValue.TLabel").pack(pady=(0, 15), padx=15)

        actions = ttk.LabelFrame(self.content, text="Acciones rápidas", padding=15)
        actions.pack(fill=tk.X, padx=20, pady=10)

        btns = [
            ("Ver todas las habitaciones", self.show_rooms),
            ("Ver todos los huéspedes", self.show_guests),
            ("Ver todas las reservas", self.show_reservations),
            ("Ver todos los pagos", self.show_payments),
        ]
        for i, (text, cmd) in enumerate(btns):
            ttk.Button(actions, text=text, command=cmd).grid(row=0, column=i, padx=8, pady=8, sticky="ew")
            actions.columnconfigure(i, weight=1)

        self._status_message("Panel de administración")

    # ------------------------------------------------------------------
    # Formulario genérico de entidad
    # ------------------------------------------------------------------
    def _entity_form(self, title, fields, save_callback):
        dialog = tk.Toplevel(self.root)
        dialog.title(title)
        dialog.geometry("450x550")
        dialog.transient(self.root)
        dialog.grab_set()

        form = ttk.Frame(dialog, padding=20)
        form.pack(fill=tk.BOTH, expand=True)

        widgets = {}
        for i, (label, key, widget_type, default, *options) in enumerate(fields):
            ttk.Label(form, text=label + ":").grid(row=i, column=0, sticky=tk.W, pady=6, padx=(0, 10))
            if widget_type == "entry":
                w = ttk.Entry(form, width=35)
                w.insert(0, default)
                w.grid(row=i, column=1, sticky=tk.W, pady=6)
            elif widget_type == "combobox":
                w = ttk.Combobox(form, state="readonly", width=33)
                w["values"] = options[0] if options else []
                w.set(default)
                w.grid(row=i, column=1, sticky=tk.W, pady=6)
            widgets[key] = w

        def do_save():
            values = {k: w.get() for k, w in widgets.items()}
            save_callback(values)
            dialog.destroy()

        btn_frame = ttk.Frame(form)
        btn_frame.grid(row=len(fields), column=0, columnspan=2, pady=20)
        ttk.Button(btn_frame, text="Guardar", command=do_save).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Cancelar", command=dialog.destroy).pack(side=tk.LEFT, padx=5)


def main():
    root = tk.Tk()
    app = HotelApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
