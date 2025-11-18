import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3

# --- Base de datos ---
def conectar_db():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS personas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            edad INTEGER NOT NULL,
            email TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

# --- Funciones CRUD ---

def insertar(nombre, edad, email):
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    # Los valores se pasan como una tupla después de la cadena SQL
    cursor.execute("INSERT INTO personas (nombre, edad, email) VALUES (?, ?, ?)", (nombre, edad, email)) 
    conn.commit()
    conn.close()
    mostrar_datos()

def mostrar_datos():
    # Elimina los datos existentes en el Treeview
    for row in tabla.get_children():
        tabla.delete(row)
        
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM personas")
    filas = cursor.fetchall()
    
    # Inserta las nuevas filas en el Treeview
    for fila in filas:
        # Aquí se asume que fila es una tupla con (id, nombre, edad, email)
        # tabla.insert('', tk.END, values=fila)
        # Se inserta cada fila al final del Treeview
        tabla.insert('', tk.END, values=fila) 
        
    conn.close()

def eliminar():
    seleccionado = tabla.focus()
    
    if not seleccionado:
        messagebox.showwarning("Eliminar", "Selecciona un registro")
        return
        
    # Obtiene los valores de la fila seleccionada
    valores = tabla.item(seleccionado, 'values') 
    
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    # El ID es el primer elemento de la tupla de valores (índice 0)
    cursor.execute("DELETE FROM personas WHERE id = ?", (valores[0],)) 
    conn.commit()
    conn.close()
    
    mostrar_datos()

def actualizar():
    seleccionado = tabla.focus()
    
    if not seleccionado:
        messagebox.showwarning("Actualizar", "Selecciona un registro")
        return
        
    # Obtiene los valores de la fila seleccionada
    valores = tabla.item(seleccionado, 'values') 
    
    # Obtiene el ID del registro a actualizar
    id = valores[0] 
    
    # Obtiene los nuevos valores de las cajas de entrada
    nombre = entry_nombre.get()
    edad = entry_edad.get()
    email = entry_email.get()
    
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    # Ejecuta la actualización. Se usa una tupla con (nombre, edad, email, id)
    cursor.execute("UPDATE personas SET nombre=?, edad=?, email=? WHERE id=?", (nombre, edad, email, id)) 
    conn.commit()
    conn.close()
    
    mostrar_datos()
    limpiar_campos()

def cargar_datos(event): # El evento es necesario para el .bind() del Treeview
    seleccionado = tabla.focus()
    
    if not seleccionado:
        return
        
    valores = tabla.item(seleccionado, 'values')
    
    # Limpia y luego inserta los datos de la fila seleccionada en las cajas de entrada
    entry_nombre.delete(0, tk.END)
    entry_nombre.insert(0, valores[1]) # El nombre está en el índice 1
    
    entry_edad.delete(0, tk.END)
    entry_edad.insert(0, valores[2]) # La edad está en el índice 2
    
    entry_email.delete(0, tk.END)
    entry_email.insert(0, valores[3]) # El email está en el índice 3


def limpiar_campos():
    entry_nombre.delete(0, tk.END)
    entry_edad.delete(0, tk.END)
    entry_email.delete(0, tk.END)


# --- Interfaz ---

conectar_db() # Crea la base de datos y la tabla si no existen

ventana = tk.Tk()
ventana.title("CRUD con Tkinter y Sqlite")
ventana.geometry("600x500")
# Establece el color de fondo de la ventana
ventana.configure(bg="#F0F0F0") 

# Frame para las entradas de datos (Formulario)
frame_form = tk.Frame(ventana, bg="#FFFFFF", padx=10, pady=10)
frame_form.pack(pady=10)

# Campo Nombre
tk.Label(frame_form, text="Nombre:", bg="#FFFFFF").grid(row=0, column=0, sticky="e")
entry_nombre = tk.Entry(frame_form, width=30)
entry_nombre.grid(row=0, column=1, padx=10, pady=5)

# Campo Edad
tk.Label(frame_form, text="Edad:", bg="#FFFFFF").grid(row=1, column=0, sticky="e")
entry_edad = tk.Entry(frame_form, width=30)
entry_edad.grid(row=1, column=1, padx=10, pady=5)

# Campo Email
tk.Label(frame_form, text="Email:", bg="#FFFFFF").grid(row=2, column=0, sticky="e")
entry_email = tk.Entry(frame_form, width=30)
entry_email.grid(row=2, column=1, padx=10, pady=5)

# Frame para los botones
frame_buttons = tk.Frame(ventana, bg="#F0F0F0")
frame_buttons.pack(pady=10)

# Botones
tk.Button(frame_buttons, text="Agregar", width=10, command=lambda: insertar(entry_nombre.get(), entry_edad.get(), entry_email.get())).grid(row=0, column=0, padx=5)
tk.Button(frame_buttons, text="Actualizar", width=10, command=actualizar).grid(row=0, column=1, padx=5)
tk.Button(frame_buttons, text="Eliminar", width=10, command=eliminar).grid(row=0, column=2, padx=5)
tk.Button(frame_buttons, text="Limpiar", width=10, command=limpiar_campos).grid(row=0, column=3, padx=5)

# Treeview (Tabla)
tabla = ttk.Treeview(ventana, columns=("ID", "Nombre", "Edad", "Email"), show="headings")

# Cabeceras de la tabla
tabla.heading("ID", text="ID")
tabla.heading("Nombre", text="Nombre")
tabla.heading("Edad", text="Edad")
tabla.heading("Email", text="Email")

# Empaqueta y configura el tamaño de la tabla
tabla.pack(padx=10, pady=10, fill="both", expand=True)

# Asocia el evento de seleccionar una fila con la función cargar_datos
tabla.bind("<<TreeviewSelect>>", cargar_datos) 

mostrar_datos() # Carga los datos iniciales al iniciar la aplicación

ventana.mainloop()