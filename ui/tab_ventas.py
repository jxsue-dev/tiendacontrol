"""Pestaña Nueva venta: armar el carrito, ver totales y confirmar la venta."""

import tkinter as tk
from tkinter import messagebox, ttk

from ui import formato_dinero


class TabVentas(ttk.Frame):
    """Selector de productos a la izquierda y carrito con totales a la derecha."""

    def __init__(self, padre, inventario, ventas, al_cambiar_datos):
        """Crea los controles. al_cambiar_datos se llama después de confirmar una venta."""
        super().__init__(padre, padding=10)
        self.inventario = inventario
        self.ventas = ventas
        self.al_cambiar_datos = al_cambiar_datos
        self.codigos_combo = []  # código de cada opción del Combobox, en el mismo orden

        # ----- Izquierda: elegir producto y cantidad -----
        izquierda = ttk.LabelFrame(self, text="Agregar producto", padding=12)
        izquierda.pack(side="left", fill="y", padx=(0, 10))

        ttk.Label(izquierda, text="Producto:").pack(anchor="w")
        self.combo_productos = ttk.Combobox(izquierda, state="readonly", width=38)
        self.combo_productos.pack(anchor="w", pady=(2, 10))

        ttk.Label(izquierda, text="Cantidad:").pack(anchor="w")
        self.cantidad = tk.StringVar(value="1")
        ttk.Spinbox(izquierda, from_=1, to=9999, textvariable=self.cantidad, width=8).pack(anchor="w", pady=(2, 10))

        ttk.Button(izquierda, text="Agregar al carrito", command=self.agregar_al_carrito).pack(anchor="w")

        # ----- Derecha: carrito y totales -----
        derecha = ttk.LabelFrame(self, text="Carrito", padding=12)
        derecha.pack(side="left", fill="both", expand=True)

        columnas = ("producto", "cantidad", "precio", "subtotal")
        self.tabla_carrito = ttk.Treeview(derecha, columns=columnas, show="headings", height=10, selectmode="browse")
        self.tabla_carrito.heading("producto", text="Producto")
        self.tabla_carrito.heading("cantidad", text="Cant.")
        self.tabla_carrito.heading("precio", text="P. unit.")
        self.tabla_carrito.heading("subtotal", text="Subtotal")
        self.tabla_carrito.column("producto", width=260, anchor="w")
        self.tabla_carrito.column("cantidad", width=70, anchor="center")
        self.tabla_carrito.column("precio", width=90, anchor="e")
        self.tabla_carrito.column("subtotal", width=100, anchor="e")
        self.tabla_carrito.pack(fill="both", expand=True)

        ttk.Button(derecha, text="Quitar", command=self.quitar).pack(anchor="w", pady=(6, 10))

        totales = ttk.Frame(derecha)
        totales.pack(fill="x")
        self.etiqueta_subtotal = ttk.Label(totales, text="Subtotal: $0.00")
        self.etiqueta_subtotal.pack(anchor="e")
        self.etiqueta_iva = ttk.Label(totales, text="IVA: $0.00")
        self.etiqueta_iva.pack(anchor="e")
        self.etiqueta_total = ttk.Label(totales, text="Total: $0.00", style="Total.TLabel")
        self.etiqueta_total.pack(anchor="e", pady=(4, 8))

        botones = ttk.Frame(derecha)
        botones.pack(fill="x")
        ttk.Button(botones, text="Cancelar", command=self.cancelar).pack(side="right")
        ttk.Button(botones, text="Confirmar venta", command=self.confirmar).pack(side="right", padx=8)

    def refrescar(self):
        """Actualiza la lista de productos del Combobox y el carrito."""
        codigo_anterior = None
        if self.combo_productos.current() >= 0:
            codigo_anterior = self.codigos_combo[self.combo_productos.current()]

        opciones = []
        self.codigos_combo = []
        for producto in self.inventario.listar():
            opciones.append(f"{producto.codigo} - {producto.nombre} ({producto.stock})")
            self.codigos_combo.append(producto.codigo)
        self.combo_productos["values"] = opciones

        # Se mantiene elegido el mismo producto si todavía existe
        if codigo_anterior in self.codigos_combo:
            self.combo_productos.current(self.codigos_combo.index(codigo_anterior))
        else:
            self.combo_productos.set("")
        self._mostrar_carrito()

    def _mostrar_carrito(self):
        """Dibuja el carrito y sus totales."""
        for fila in self.tabla_carrito.get_children():
            self.tabla_carrito.delete(fila)
        for detalle in self.ventas.carrito:
            self.tabla_carrito.insert("", "end", iid=detalle.codigo, values=(
                detalle.nombre,
                detalle.cantidad,
                formato_dinero(detalle.precio_unitario),
                formato_dinero(detalle.subtotal()),
            ))
        subtotal, iva, total = self.ventas.calcular_totales()
        porcentaje = self.ventas.tasa_iva() * 100
        self.etiqueta_subtotal.configure(text=f"Subtotal: {formato_dinero(subtotal)}")
        self.etiqueta_iva.configure(text=f"IVA ({porcentaje:g} %): {formato_dinero(iva)}")
        self.etiqueta_total.configure(text=f"Total: {formato_dinero(total)}")

    def agregar_al_carrito(self):
        """Agrega el producto elegido; si no hay stock suficiente muestra un aviso."""
        indice = self.combo_productos.current()
        if indice < 0:
            messagebox.showwarning("Nueva venta", "Seleccione un producto.", parent=self)
            return
        try:
            self.ventas.agregar_al_carrito(self.codigos_combo[indice], self.cantidad.get())
        except ValueError as error:
            messagebox.showerror("No se pudo agregar", str(error), parent=self)
            return
        self.cantidad.set("1")
        self._mostrar_carrito()

    def quitar(self):
        """Quita del carrito el producto seleccionado."""
        seleccion = self.tabla_carrito.selection()
        if len(seleccion) == 0:
            messagebox.showwarning("Nueva venta", "Seleccione un producto del carrito.", parent=self)
            return
        self.ventas.quitar_del_carrito(seleccion[0])
        self._mostrar_carrito()

    def cancelar(self):
        """Vacía el carrito."""
        if len(self.ventas.carrito) == 0:
            return
        if messagebox.askyesno("Cancelar venta", "¿Vaciar el carrito?", parent=self):
            self.ventas.vaciar_carrito()
            self._mostrar_carrito()

    def confirmar(self):
        """Confirma la venta, muestra un resumen y refresca las demás pestañas."""
        try:
            venta = self.ventas.confirmar_venta()
        except ValueError as error:
            messagebox.showerror("No se pudo confirmar", str(error), parent=self)
            return

        lineas = [f"Venta N.º {venta.id}  —  {venta.fecha_hora.replace('T', ' ')}", ""]
        for detalle in venta.detalles:
            lineas.append(f"{detalle.cantidad} x {detalle.nombre}: {formato_dinero(detalle.subtotal())}")
        lineas.append("")
        lineas.append(f"Subtotal: {formato_dinero(venta.subtotal)}")
        lineas.append(f"IVA: {formato_dinero(venta.iva)}")
        lineas.append(f"TOTAL: {formato_dinero(venta.total)}")
        messagebox.showinfo("Venta registrada", "\n".join(lineas), parent=self)
        self.al_cambiar_datos()
