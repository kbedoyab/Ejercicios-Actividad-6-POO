import tkinter as tk
from tkinter import ttk, messagebox
from dataclasses import dataclass
from pathlib import Path

ARCHIVO = Path(__file__).with_name("friendsContact.txt")

@dataclass
class Contacto:
    identificador: int
    nombre: str
    telefono: str
    correo: str

class GestorContactos:
    def __init__(self, ruta=ARCHIVO):
        self.ruta = Path(ruta)
        self.ruta.touch(exist_ok=True)

    def leer(self):
        contactos = []
        with self.ruta.open("r", encoding="utf-8") as archivo:
            for linea in archivo:
                partes = linea.rstrip("\\n").split("|")
                if len(partes) == 4:
                    try:
                        contactos.append(Contacto(int(partes[0]), *partes[1:]))
                    except ValueError:
                        continue
        return contactos

    def crear(self, nombre, telefono, correo):
        self._validar(nombre, telefono, correo)
        contactos = self.leer()
        nuevo_id = max((c.identificador for c in contactos), default=0) + 1
        contacto = Contacto(nuevo_id, nombre.strip(), telefono.strip(), correo.strip())
        with self.ruta.open("a", encoding="utf-8") as archivo:
            archivo.write(f"{contacto.identificador}|{contacto.nombre}|{contacto.telefono}|{contacto.correo}\\n")
        return contacto

    def actualizar(self, identificador, nombre, telefono, correo):
        self._validar(nombre, telefono, correo)
        contactos = self.leer()
        for c in contactos:
            if c.identificador == identificador:
                c.nombre, c.telefono, c.correo = nombre.strip(), telefono.strip(), correo.strip()
                self._guardar(contactos)
                return
        raise ValueError("No existe un contacto con ese identificador.")

    def eliminar(self, identificador):
        contactos = self.leer()
        nuevos = [c for c in contactos if c.identificador != identificador]
        if len(nuevos) == len(contactos):
            raise ValueError("No existe un contacto con ese identificador.")
        self._guardar(nuevos)

    def _guardar(self, contactos):
        with self.ruta.open("w", encoding="utf-8") as archivo:
            for c in contactos:
                archivo.write(f"{c.identificador}|{c.nombre}|{c.telefono}|{c.correo}\\n")

    @staticmethod
    def _validar(nombre, telefono, correo):
        if not nombre.strip() or not telefono.strip() or not correo.strip():
            raise ValueError("Todos los campos son obligatorios.")
        if any("|" in v or "\\n" in v for v in (nombre, telefono, correo)):
            raise ValueError("Los campos no pueden contener | ni saltos de línea.")

class AplicacionContactos:
    def __init__(self, root):
        self.root = root
        self.root.title("Gestión de contactos — CRUD")
        self.root.geometry("850x570")
        self.gestor = GestorContactos()
        self.seleccionado = None
        self._construir_interfaz()
        self.leer_contactos()

    def _construir_interfaz(self):
        principal = ttk.Frame(self.root, padding=16)
        principal.pack(fill="both", expand=True)
        ttk.Label(principal, text="GESTIÓN DE CONTACTOS", font=("Arial", 18, "bold")).pack(pady=(0, 12))
        formulario = ttk.LabelFrame(principal, text="Datos del contacto", padding=12)
        formulario.pack(fill="x")
        self.campos = {}
        for fila, (clave, etiqueta) in enumerate((("nombre", "Nombre"), ("telefono", "Teléfono"), ("correo", "Correo electrónico"))):
            ttk.Label(formulario, text=etiqueta).grid(row=fila, column=0, sticky="w", padx=6, pady=5)
            entrada = ttk.Entry(formulario, width=55)
            entrada.grid(row=fila, column=1, sticky="ew", padx=6, pady=5)
            self.campos[clave] = entrada
        formulario.columnconfigure(1, weight=1)
        botones = ttk.Frame(principal)
        botones.pack(fill="x", pady=12)
        ttk.Button(botones, text="Create", command=self.crear).pack(side="left", padx=4)
        ttk.Button(botones, text="Read", command=self.leer_contactos).pack(side="left", padx=4)
        ttk.Button(botones, text="Update", command=self.actualizar).pack(side="left", padx=4)
        ttk.Button(botones, text="Delete", command=self.eliminar).pack(side="left", padx=4)
        ttk.Button(botones, text="Limpiar", command=self.limpiar).pack(side="right", padx=4)
        ttk.Label(principal, text="Contactos almacenados en friendsContact.txt", font=("Arial", 10, "bold")).pack(anchor="w")
        columnas = ("id", "nombre", "telefono", "correo")
        self.tabla = ttk.Treeview(principal, columns=columnas, show="headings", height=13)
        for col, titulo, ancho in (("id","ID",55),("nombre","Nombre",190),("telefono","Teléfono",150),("correo","Correo electrónico",300)):
            self.tabla.heading(col, text=titulo)
            self.tabla.column(col, width=ancho, anchor="center")
        self.tabla.pack(fill="both", expand=True, pady=8)
        self.tabla.bind("<<TreeviewSelect>>", self.seleccionar)
        self.estado = tk.StringVar(value=f"Archivo: {self.gestor.ruta}")
        ttk.Label(principal, textvariable=self.estado).pack(anchor="w")

    def _datos(self):
        return tuple(self.campos[k].get() for k in ("nombre","telefono","correo"))

    def crear(self):
        try:
            c = self.gestor.crear(*self._datos())
            self.leer_contactos()
            self.limpiar()
            self.estado.set(f"Contacto {c.identificador} creado correctamente.")
        except (ValueError, OSError) as e:
            messagebox.showerror("Create", str(e), parent=self.root)

    def leer_contactos(self):
        try:
            self.tabla.delete(*self.tabla.get_children())
            for c in self.gestor.leer():
                self.tabla.insert("", "end", values=(c.identificador,c.nombre,c.telefono,c.correo))
            self.estado.set(f"Registros leídos desde {self.gestor.ruta}.")
        except OSError as e:
            messagebox.showerror("Read", str(e), parent=self.root)

    def actualizar(self):
        if self.seleccionado is None:
            messagebox.showwarning("Update","Seleccione un contacto de la tabla.",parent=self.root)
            return
        try:
            self.gestor.actualizar(self.seleccionado,*self._datos())
            self.leer_contactos()
            self.limpiar()
            self.estado.set("Contacto actualizado.")
        except (ValueError,OSError) as e:
            messagebox.showerror("Update",str(e),parent=self.root)

    def eliminar(self):
        if self.seleccionado is None:
            messagebox.showwarning("Delete","Seleccione un contacto de la tabla.",parent=self.root)
            return
        if not messagebox.askyesno("Confirmar","¿Desea eliminar el contacto seleccionado?",parent=self.root):
            return
        try:
            self.gestor.eliminar(self.seleccionado)
            self.leer_contactos()
            self.limpiar()
            self.estado.set("Contacto eliminado.")
        except (ValueError,OSError) as e:
            messagebox.showerror("Delete",str(e),parent=self.root)

    def seleccionar(self, _evento):
        seleccion = self.tabla.selection()
        if not seleccion:
            return
        valores = self.tabla.item(seleccion[0],"values")
        self.seleccionado = int(valores[0])
        for clave, valor in zip(("nombre","telefono","correo"),valores[1:]):
            self.campos[clave].delete(0,"end")
            self.campos[clave].insert(0,valor)

    def limpiar(self):
        for entrada in self.campos.values():
            entrada.delete(0,"end")
        self.seleccionado = None
        self.tabla.selection_remove(self.tabla.selection())

if __name__ == "__main__":
    ventana = tk.Tk()
    app = AplicacionContactos(ventana)
    ventana.mainloop()
