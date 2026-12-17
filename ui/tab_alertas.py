"""Pestaña Alertas: productos agotados (rojo) y con stock bajo (amarillo)."""

from tkinter import ttk


class TabAlertas(ttk.Frame):
    """Tabla de productos que necesitan reposición."""

    def __init__(self, padre, inventario):
        """Crea la tabla y el mensaje de 'todo en orden'."""
        super().__init__(padre, padding=10)
        self.inventario = inventario

        ttk.Label(self, text="Productos que necesitan reposición", style="Titulo.TLabel").pack(anchor="w", pady=(0, 8))

        columnas = ("codigo", "nombre", "stock", "minimo", "estado")
        self.tabla = ttk.Treeview(self, columns=columnas, show="headings")
        self.tabla.heading("codigo", text="Código")
        self.tabla.heading("nombre", text="Nombre")
        self.tabla.heading("stock", text="Stock")
        self.tabla.heading("minimo", text="Mín.")
        self.tabla.heading("estado", text="Estado")
        self.tabla.column("codigo", width=90, anchor="center")
        self.tabla.column("nombre", width=300, anchor="w")
        self.tabla.column("stock", width=80, anchor="center")
        self.tabla.column("minimo", width=80, anchor="center")
        self.tabla.column("estado", width=120, anchor="center")
        self.tabla.tag_configure("agotado", background="#f8d0d0")
        self.tabla.tag_configure("bajo", background="#fff3c4")
        self.tabla.pack(fill="both", expand=True)

        self.mensaje = ttk.Label(self, text="", font=("Segoe UI", 12))
        self.mensaje.pack(anchor="w", pady=(8, 0))

    def refrescar(self):
        """Vuelve a llenar la tabla con los productos en alerta."""
        for fila in self.tabla.get_children():
            self.tabla.delete(fila)
        alertas = self.inventario.productos_en_alerta()
        for producto in alertas:
            estado = producto.estado()
            if estado == "agotado":
                texto_estado = "Agotado"
            else:
                texto_estado = "Stock bajo"
            self.tabla.insert("", "end", values=(
                producto.codigo, producto.nombre, producto.stock, producto.stock_minimo, texto_estado,
            ), tags=(estado,))

        if len(alertas) == 0:
            self.mensaje.configure(text="✔ Todo el inventario está en orden.")
        else:
            self.mensaje.configure(text=f"{len(alertas)} producto(s) necesitan reposición.")
