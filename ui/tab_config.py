"""Pestaña Configuración: nombre de la tienda y porcentaje de IVA."""

from tkinter import messagebox, ttk


class TabConfig(ttk.Frame):
    """Formulario para cambiar la configuración de la tienda."""

    def __init__(self, padre, ventas, al_cambiar_datos):
        """Crea el formulario. al_cambiar_datos se llama después de guardar."""
        super().__init__(padre, padding=20)
        self.ventas = ventas
        self.al_cambiar_datos = al_cambiar_datos

        ttk.Label(self, text="Configuración de la tienda", style="Titulo.TLabel").grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(0, 12))

        ttk.Label(self, text="Nombre de la tienda:").grid(row=1, column=0, sticky="w", pady=6)
        self.entrada_nombre = ttk.Entry(self, width=36)
        self.entrada_nombre.grid(row=1, column=1, sticky="w", padx=(8, 0))

        ttk.Label(self, text="IVA (%):").grid(row=2, column=0, sticky="w", pady=6)
        self.entrada_iva = ttk.Entry(self, width=10)
        self.entrada_iva.grid(row=2, column=1, sticky="w", padx=(8, 0))
        ttk.Label(self, text="Valor entre 0 y 100. En Ecuador es 15 %.", foreground="#666666").grid(
            row=3, column=1, sticky="w", padx=(8, 0))

        ttk.Button(self, text="Guardar configuración", command=self.guardar).grid(
            row=4, column=0, columnspan=2, sticky="w", pady=(16, 0))

    def refrescar(self):
        """Muestra la configuración guardada."""
        config = self.ventas.obtener_config()
        self.entrada_nombre.delete(0, "end")
        self.entrada_nombre.insert(0, config["nombre_tienda"])
        self.entrada_iva.delete(0, "end")
        self.entrada_iva.insert(0, f"{config['iva'] * 100:g}")

    def guardar(self):
        """Valida y guarda la configuración."""
        try:
            self.ventas.guardar_config(self.entrada_nombre.get(), self.entrada_iva.get())
        except ValueError as error:
            messagebox.showerror("Datos no válidos", str(error), parent=self)
            return
        messagebox.showinfo("Configuración", "Configuración guardada.", parent=self)
        self.al_cambiar_datos()
