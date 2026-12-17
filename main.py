"""Punto de entrada de TiendaControl: crea los servicios y abre la ventana."""

from datos.repositorio import Repositorio
from servicios.inventario_servicio import InventarioServicio
from servicios.reporte_servicio import ReporteServicio
from servicios.venta_servicio import VentaServicio
from ui.ventana_principal import VentanaPrincipal


def main():
    """Prepara los datos y los servicios, y arranca la interfaz."""
    repositorio = Repositorio()
    repositorio.crear_datos_ejemplo_si_falta()

    inventario = InventarioServicio(repositorio)
    ventas = VentaServicio(repositorio, inventario)
    reportes = ReporteServicio(repositorio)

    ventana = VentanaPrincipal(inventario, ventas, reportes)
    ventana.mainloop()


if __name__ == "__main__":
    main()
