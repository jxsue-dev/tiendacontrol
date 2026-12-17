"""Ventana principal: un Notebook con las 5 pestañas de la aplicación."""

import tkinter as tk
from tkinter import ttk

from ui.tab_inventario import TabInventario


class VentanaPrincipal(tk.Tk):
    """Ventana de la aplicación con sus pestañas."""

    def __init__(self, inventario, ventas, reportes):
        """Crea la ventana y las pestañas; recibe los servicios ya creados."""
        super().__init__()
        self.inventario = inventario
        self.ventas = ventas
        self.reportes = reportes

        self.geometry("1000x650")
        self.minsize(900, 560)
        self._configurar_estilo()

        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True, padx=8, pady=8)

        self.pestanas = []
        self.tab_inventario = TabInventario(self.notebook, inventario, self.refrescar_todo)
        self._agregar_pestana(self.tab_inventario, "Inventario")
        self.tab_alertas = None

        self.notebook.bind("<<NotebookTabChanged>>", self._al_cambiar_pestana)
        self.refrescar_todo()

    def _agregar_pestana(self, pestana, titulo):
        """Agrega una pestaña al Notebook y la recuerda para refrescarla."""
        self.notebook.add(pestana, text=titulo)
        self.pestanas.append(pestana)

    def _configurar_estilo(self):
        """Usa el tema 'clam' y fuentes legibles."""
        estilo = ttk.Style(self)
        estilo.theme_use("clam")
        estilo.configure(".", font=("Segoe UI", 10))
        estilo.configure("Treeview", rowheight=26)
        estilo.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))
        estilo.configure("TNotebook.Tab", padding=(14, 6))
        estilo.configure("Titulo.TLabel", font=("Segoe UI", 13, "bold"))
        estilo.configure("Total.TLabel", font=("Segoe UI", 20, "bold"), foreground="#1f5f99")
        estilo.configure("Tarjeta.TFrame", background="#eef4fb", relief="solid", borderwidth=1)
        estilo.configure("TarjetaTitulo.TLabel", background="#eef4fb", font=("Segoe UI", 10))
        estilo.configure("TarjetaValor.TLabel", background="#eef4fb", font=("Segoe UI", 20, "bold"))

    def _al_cambiar_pestana(self, evento):
        """Refresca la pestaña que el usuario acaba de abrir."""
        indice = self.notebook.index(self.notebook.select())
        self.pestanas[indice].refrescar()
        self._actualizar_titulos()

    def _actualizar_titulos(self):
        """Pone el nombre de la tienda en la ventana y el número de alertas en su pestaña."""
        nombre_tienda = self.ventas.obtener_config()["nombre_tienda"]
        self.title(f"TiendaControl — {nombre_tienda}")
        if self.tab_alertas is not None:
            cantidad = len(self.inventario.productos_en_alerta())
            if cantidad > 0:
                self.notebook.tab(self.tab_alertas, text=f"Alertas ({cantidad})")
            else:
                self.notebook.tab(self.tab_alertas, text="Alertas")

    def refrescar_todo(self):
        """Vuelve a cargar los datos de todas las pestañas (después de un cambio)."""
        for pestana in self.pestanas:
            pestana.refrescar()
        self._actualizar_titulos()
