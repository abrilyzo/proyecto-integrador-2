import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox

def conectar():
    conn = sqlite3.connect("hotel.db")
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS habitaciones (
            id_habitacion INTEGER PRIMARY KEY AUTOINCREMENT,
            numero INTEGER UNIQUE,
            tipo TEXT,
            precio REAL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS reservas (
            id_reserva INTEGER PRIMARY KEY AUTOINCREMENT,
            id_habitacion INTEGER,
            cliente TEXT,
            fecha_ingreso TEXT,
            fecha_salida TEXT,
            FOREIGN KEY(id_habitacion) REFERENCES habitaciones(id_habitacion)
        )
    """)
    conn.commit()
    conn.close()

def agregar_habitacion():
    def guardar():
        numero = entry_num.get()
        tipo = entry_tipo.get()
        precio = entry_precio.get()

        if not numero or not tipo or not precio:
            messagebox.showwarning("Atención", "Todos los campos son obligatorios")
            return

        try:
            conn = sqlite3.connect("hotel.db")
            cursor = conn.cursor()
            cursor.execute("INSERT INTO habitaciones (numero, tipo, precio) VALUES (?, ?, ?)",
                           (numero, tipo, precio))
            conn.commit()
            conn.close()
            messagebox.showinfo("Éxito", "Habitación agregada correctamente")
            win.destroy()
        except sqlite3.IntegrityError:
            messagebox.showerror("Error", "El número de habitación ya existe")

    win = tk.Toplevel(root)
    win.title("Agregar Habitación")

    tk.Label(win, text="Número:").grid(row=0, column=0, padx=5, pady=5)
    entry_num = tk.Entry(win)
    entry_num.grid(row=0, column=1, padx=5, pady=5)

    tk.Label(win, text="Tipo:").grid(row=1, column=0, padx=5, pady=5)
    entry_tipo = tk.Entry(win)
    entry_tipo.grid(row=1, column=1, padx=5, pady=5)

    tk.Label(win, text="Precio:").grid(row=2, column=0, padx=5, pady=5)
    entry_precio = tk.Entry(win)
    entry_precio.grid(row=2, column=1, padx=5, pady=5)

    tk.Button(win, text="Guardar", command=guardar).grid(row=3, column=0, columnspan=2, pady=10)


def agregar_reserva():
    def guardar():
        cliente = entry_cliente.get()
        fecha_in = entry_ingreso.get()
        fecha_out = entry_salida.get()
        habitacion = combo_habitacion.get()

        if not cliente or not fecha_in or not fecha_out or not habitacion:
            messagebox.showwarning("Atención", "Todos los campos son obligatorios")
            return

        id_habitacion = habitacion.split(" - ")[0]

        conn = sqlite3.connect("hotel.db")
        cursor = conn.cursor()
        cursor.execute("INSERT INTO reservas (id_habitacion, cliente, fecha_ingreso, fecha_salida) VALUES (?, ?, ?, ?)",
                       (id_habitacion, cliente, fecha_in, fecha_out))
        conn.commit()
        conn.close()

        messagebox.showinfo("Éxito", "Reserva agregada correctamente")
        win.destroy()

    win = tk.Toplevel(root)
    win.title("Agregar Reserva")

    tk.Label(win, text="Cliente:").grid(row=0, column=0, padx=5, pady=5)
    entry_cliente = tk.Entry(win)
    entry_cliente.grid(row=0, column=1, padx=5, pady=5)

    tk.Label(win, text="Fecha Ingreso (AAAA-MM-DD):").grid(row=1, column=0, padx=5, pady=5)
    entry_ingreso = tk.Entry(win)
    entry_ingreso.grid(row=1, column=1, padx=5, pady=5)

    tk.Label(win, text="Fecha Salida (AAAA-MM-DD):").grid(row=2, column=0, padx=5, pady=5)
    entry_salida = tk.Entry(win)
    entry_salida.grid(row=2, column=1, padx=5, pady=5)

    tk.Label(win, text="Habitación:").grid(row=3, column=0, padx=5, pady=5)
    combo_habitacion = ttk.Combobox(win)

    conn = sqlite3.connect("hotel.db")
    cursor = conn.cursor()
    cursor.execute("SELECT id_habitacion, numero, tipo FROM habitaciones")
    habitaciones = cursor.fetchall()
    conn.close()

    combo_habitacion["values"] = [f"{h[0]} - N°{h[1]} ({h[2]})" for h in habitaciones]
    combo_habitacion.grid(row=3, column=1, padx=5, pady=5)

    tk.Button(win, text="Guardar", command=guardar).grid(row=4, column=0, columnspan=2, pady=10)


def mostrar_join():
    conn = sqlite3.connect("hotel.db")
    cursor = conn.cursor()
    cursor.execute("""
        SELECT r.id_reserva, r.cliente, r.fecha_ingreso, r.fecha_salida,
               h.numero, h.tipo, h.precio
        FROM reservas r
        INNER JOIN habitaciones h ON r.id_habitacion = h.id_habitacion
    """)
    filas = cursor.fetchall()
    conn.close()

    for i in tree.get_children():
        tree.delete(i)
    for fila in filas:
        tree.insert("", tk.END, values=fila)

root = tk.Tk()
root.title("Sistema de Reservas de Hotel")

frame_btns = tk.Frame(root)
frame_btns.pack(pady=10)

btn_hab = tk.Button(frame_btns, text="Agregar Habitación", command=agregar_habitacion)
btn_hab.grid(row=0, column=0, padx=5)

btn_res = tk.Button(frame_btns, text="Agregar Reserva", command=agregar_reserva)
btn_res.grid(row=0, column=1, padx=5)

btn_join = tk.Button(frame_btns, text="Ver Reservas con Habitaciones", command=mostrar_join)
btn_join.grid(row=0, column=2, padx=5)

cols = ("ID Reserva", "Cliente", "Ingreso", "Salida", "N° Habitación", "Tipo", "Precio")
tree = ttk.Treeview(root, columns=cols, show="headings")
for col in cols:
    tree.heading(col, text=col)
tree.pack(fill="both", expand=True)

conectar()
root.mainloop()