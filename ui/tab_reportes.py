"""Pestaña Reportes: resumen del día, top 5 e historial por fechas."""

from datetime import date
from tkinter import messagebox, ttk

from ui import formato_dinero


class TabReportes(ttk.Frame):
    """Tarjetas con los números del día, top 5 de productos e historial."""

    def __init__(self, padre, reportes):
        """Crea las tarjetas, la tabla del top 5 y el historial."""
        super().__init__(padre, padding=10)
        self.reportes = reportes

        # ----- Tarjetas -----
        tarjetas = ttk.Frame(self)
        tarjetas.pack(fill="x", pady=(0, 10))
        self.valor_vendido = self._crear_tarjeta(tarjetas, "Vendido hoy (con IVA)")
        self.valor_ganancia = self._crear_tarjeta(tarjetas, "Ganancia hoy")
        self.valor_numero = self._crear_tarjeta(tarjetas, "N.º de ventas hoy")

        cuerpo = ttk.Frame(self)
        cuerpo.pack(fill="both", expand=True)

        # ----- Top 5 -----
        marco_top = ttk.LabelFrame(cuerpo, text="Top 5 productos más vendidos", padding=8)
        marco_top.pack(side="left", fill="y", padx=(0, 10))
        self.tabla_top = ttk.Treeview(marco_top, columns=("producto", "unidades"), show="headings", height=6)
        self.tabla_top.heading("producto", text="Producto")
        self.tabla_top.heading("unidades", text="Unidades")
        self.tabla_top.column("producto", width=200, anchor="w")
        self.tabla_top.column("unidades", width=80, anchor="center")
        self.tabla_top.pack(fill="both", expand=True)

        # ----- Historial -----
        marco_historial = ttk.LabelFrame(cuerpo, text="Historial de ventas", padding=8)
        marco_historial.pack(side="left", fill="both", expand=True)

        filtros = ttk.Frame(marco_historial)
        filtros.pack(fill="x", pady=(0, 6))
        hoy = date.today().isoformat()
        ttk.Label(filtros, text="Desde (AAAA-MM-DD):").pack(side="left")
        self.entrada_desde = ttk.Entry(filtros, width=12)
        self.entrada_desde.insert(0, hoy[:8] + "01")  # primer día del mes
        self.entrada_desde.pack(side="left", padx=(4, 12))
        ttk.Label(filtros, text="Hasta:").pack(side="left")
        self.entrada_hasta = ttk.Entry(filtros, width=12)
        self.entrada_hasta.insert(0, hoy)
        self.entrada_hasta.pack(side="left", padx=(4, 12))
        ttk.Button(filtros, text="Filtrar", command=self.filtrar).pack(side="left")

        columnas = ("id", "fecha", "productos", "subtotal", "iva", "total")
        self.tabla_historial = ttk.Treeview(marco_historial, columns=columnas, show="headings")
        titulos = ["N.º", "Fecha y hora", "Unidades", "Subtotal", "IVA", "Total"]
        anchos = [50, 150, 80, 90, 80, 90]
        for indice in range(len(columnas)):
            self.tabla_historial.heading(columnas[indice], text=titulos[indice])
            self.tabla_historial.column(columnas[indice], width=anchos[indice], anchor="center")
        self.tabla_historial.pack(fill="both", expand=True)
        self.etiqueta_total_historial = ttk.Label(marco_historial, text="")
        self.etiqueta_total_historial.pack(anchor="e", pady=(6, 0))

    def _crear_tarjeta(self, padre, titulo):
        """Crea una tarjeta con un título y un valor grande; devuelve la etiqueta del valor."""
        tarjeta = ttk.Frame(padre, style="Tarjeta.TFrame", padding=14)
        tarjeta.pack(side="left", fill="x", expand=True, padx=5)
        ttk.Label(tarjeta, text=titulo, style="TarjetaTitulo.TLabel").pack(anchor="w")
        valor = ttk.Label(tarjeta, text="-", style="TarjetaValor.TLabel")
        valor.pack(anchor="w")
        return valor

    def refrescar(self):
        """Recalcula las tarjetas, el top 5 y el historial."""
        self.valor_vendido.configure(text=formato_dinero(self.reportes.total_vendido()))
        self.valor_ganancia.configure(text=formato_dinero(self.reportes.ganancia()))
        self.valor_numero.configure(text=str(len(self.reportes.ventas_del_dia())))

        for fila in self.tabla_top.get_children():
            self.tabla_top.delete(fila)
        for nombre, unidades in self.reportes.top_productos(5):
            self.tabla_top.insert("", "end", values=(nombre, unidades))

        self.filtrar(mostrar_errores=False)

    def filtrar(self, mostrar_errores=True):
        """Muestra las ventas entre las fechas 'desde' y 'hasta'."""
        try:
            ventas = self.reportes.historial(self.entrada_desde.get(), self.entrada_hasta.get())
        except ValueError as error:
            if mostrar_errores:
                messagebox.showerror("Fechas no válidas", str(error), parent=self)
            return

        for fila in self.tabla_historial.get_children():
            self.tabla_historial.delete(fila)
        suma_total = 0.0
        for venta in ventas:
            unidades = 0
            for detalle in venta.detalles:
                unidades = unidades + detalle.cantidad
            self.tabla_historial.insert("", "end", values=(
                venta.id,
                venta.fecha_hora.replace("T", " "),
                unidades,
                formato_dinero(venta.subtotal),
                formato_dinero(venta.iva),
                formato_dinero(venta.total),
            ))
            suma_total = suma_total + venta.total
        self.etiqueta_total_historial.configure(
            text=f"{len(ventas)} venta(s) — Total: {formato_dinero(round(suma_total, 2))}"
        )
