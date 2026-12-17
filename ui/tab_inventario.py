"""Pestaña Inventario: buscar, agregar, editar y eliminar productos."""

import tkinter as tk
from tkinter import messagebox, ttk

from ui import formato_dinero

# (clave del producto, texto de la columna, ancho)
COLUMNAS = [
    ("codigo", "Código", 80),
    ("nombre", "Nombre", 240),
    ("categoria", "Categoría", 130),
    ("precio_compra", "P. compra", 90),
    ("precio_venta", "P. venta", 90),
    ("stock", "Stock", 70),
    ("stock_minimo", "Mín.", 70),
]

# (clave, etiqueta) de los campos del formulario
CAMPOS_FORMULARIO = [
    ("codigo", "Código"),
    ("nombre", "Nombre"),
    ("categoria", "Categoría"),
    ("precio_compra", "Precio de compra ($)"),
    ("precio_venta", "Precio de venta ($)"),
    ("stock", "Stock"),
    ("stock_minimo", "Stock mínimo"),
]


class TabInventario(ttk.Frame):
    """Lista de productos con buscador y botones de acción."""

    def __init__(self, padre, inventario, al_cambiar_datos):
        """Crea los controles. al_cambiar_datos se llama después de cada cambio."""
        super().__init__(padre, padding=10)
        self.inventario = inventario
        self.al_cambiar_datos = al_cambiar_datos

        # Buscador
        barra = ttk.Frame(self)
        barra.pack(fill="x", pady=(0, 8))
        ttk.Label(barra, text="Buscar (código o nombre):").pack(side="left")
        self.texto_busqueda = tk.StringVar()
        self.texto_busqueda.trace_add("write", lambda *args: self.refrescar())
        entrada = ttk.Entry(barra, textvariable=self.texto_busqueda, width=40)
        entrada.pack(side="left", padx=8)

        # Tabla de productos
        marco_tabla = ttk.Frame(self)
        marco_tabla.pack(fill="both", expand=True)
        claves = []
        for clave, _texto, _ancho in COLUMNAS:
            claves.append(clave)
        self.tabla = ttk.Treeview(marco_tabla, columns=claves, show="headings", selectmode="browse")
        for clave, texto, ancho in COLUMNAS:
            self.tabla.heading(clave, text=texto)
            if clave in ("nombre", "categoria"):
                self.tabla.column(clave, width=ancho, anchor="w")
            else:
                self.tabla.column(clave, width=ancho, anchor="center")
        barra_desplazamiento = ttk.Scrollbar(marco_tabla, orient="vertical", command=self.tabla.yview)
        self.tabla.configure(yscrollcommand=barra_desplazamiento.set)
        self.tabla.pack(side="left", fill="both", expand=True)
        barra_desplazamiento.pack(side="right", fill="y")
        self.tabla.bind("<Double-1>", lambda evento: self.editar())

        # Botones
        botones = ttk.Frame(self)
        botones.pack(fill="x", pady=(8, 0))
        ttk.Button(botones, text="Agregar", command=self.agregar).pack(side="left")
        ttk.Button(botones, text="Editar", command=self.editar).pack(side="left", padx=8)
        ttk.Button(botones, text="Eliminar", command=self.eliminar).pack(side="left")

    def refrescar(self):
        """Vuelve a llenar la tabla con los productos que coinciden con la búsqueda."""
        for fila in self.tabla.get_children():
            self.tabla.delete(fila)
        for producto in self.inventario.buscar(self.texto_busqueda.get()):
            self.tabla.insert("", "end", iid=producto.codigo, values=(
                producto.codigo,
                producto.nombre,
                producto.categoria,
                formato_dinero(producto.precio_compra),
                formato_dinero(producto.precio_venta),
                producto.stock,
                producto.stock_minimo,
            ))

    def _producto_seleccionado(self):
        """Devuelve el producto seleccionado en la tabla, o None (avisando al usuario)."""
        seleccion = self.tabla.selection()
        if len(seleccion) == 0:
            messagebox.showwarning("Inventario", "Primero seleccione un producto de la lista.", parent=self)
            return None
        return self.inventario.obtener(seleccion[0])

    def agregar(self):
        """Abre el formulario vacío para agregar un producto."""
        def guardar(datos):
            producto = self.inventario.producto_desde_formulario(datos)
            self.inventario.agregar(producto)

        FormularioProducto(self, "Agregar producto", None, guardar)
        self.al_cambiar_datos()

    def editar(self):
        """Abre el formulario con los datos del producto seleccionado."""
        producto = self._producto_seleccionado()
        if producto is None:
            return

        def guardar(datos):
            self.inventario.editar(producto.codigo, datos)

        FormularioProducto(self, "Editar producto", producto.a_dict(), guardar)
        self.al_cambiar_datos()

    def eliminar(self):
        """Elimina el producto seleccionado después de pedir confirmación."""
        producto = self._producto_seleccionado()
        if producto is None:
            return
        respuesta = messagebox.askyesno(
            "Eliminar producto",
            f"¿Seguro que desea eliminar el producto «{producto.nombre}» ({producto.codigo})?",
            parent=self,
        )
        if respuesta:
            self.inventario.eliminar(producto.codigo)
            self.al_cambiar_datos()


class FormularioProducto(tk.Toplevel):
    """Ventana modal con el formulario de un producto."""

    def __init__(self, padre, titulo, datos_iniciales, al_guardar):
        """Crea el formulario; al_guardar(datos) puede lanzar ValueError."""
        super().__init__(padre)
        self.title(titulo)
        self.resizable(False, False)
        self.transient(padre.winfo_toplevel())
        self.al_guardar = al_guardar

        marco = ttk.Frame(self, padding=16)
        marco.pack(fill="both", expand=True)

        self.entradas = {}
        fila = 0
        for clave, etiqueta in CAMPOS_FORMULARIO:
            ttk.Label(marco, text=etiqueta + ":").grid(row=fila, column=0, sticky="w", pady=4)
            entrada = ttk.Entry(marco, width=32)
            entrada.grid(row=fila, column=1, pady=4, padx=(8, 0))
            if datos_iniciales is not None:
                entrada.insert(0, str(datos_iniciales[clave]))
            self.entradas[clave] = entrada
            fila = fila + 1

        if datos_iniciales is not None:
            self.entradas["codigo"].configure(state="disabled")  # el código no se cambia

        botones = ttk.Frame(marco)
        botones.grid(row=fila, column=0, columnspan=2, pady=(12, 0), sticky="e")
        ttk.Button(botones, text="Guardar", command=self.guardar).pack(side="left")
        ttk.Button(botones, text="Cancelar", command=self.destroy).pack(side="left", padx=(8, 0))

        self.bind("<Return>", lambda evento: self.guardar())
        self.bind("<Escape>", lambda evento: self.destroy())

        # Modal: bloquea la ventana principal hasta cerrar el formulario
        self.grab_set()
        if datos_iniciales is None:
            self.entradas["codigo"].focus_set()
        else:
            self.entradas["nombre"].focus_set()
        self.wait_window()

    def guardar(self):
        """Envía los datos al servicio; si hay un error de validación lo muestra."""
        datos = {}
        for clave in self.entradas:
            datos[clave] = self.entradas[clave].get()
        try:
            self.al_guardar(datos)
        except ValueError as error:
            messagebox.showerror("Datos no válidos", str(error), parent=self)
            return
        self.destroy()
