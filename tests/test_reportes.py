"""Pruebas del servicio de reportes."""

import tempfile
import unittest

from datos.repositorio import Repositorio
from modelos.producto import Producto
from modelos.venta import DetalleVenta, Venta
from servicios.inventario_servicio import InventarioServicio
from servicios.reporte_servicio import ReporteServicio
from servicios.venta_servicio import VentaServicio


class PruebasReportes(unittest.TestCase):
    """Casos de prueba de los reportes."""

    def setUp(self):
        """Prepara inventario, ventas y reportes en una carpeta temporal."""
        self.carpeta = tempfile.TemporaryDirectory()
        self.repositorio = Repositorio(self.carpeta.name)
        self.repositorio.guardar_config({"nombre_tienda": "Prueba", "iva": 0.15})
        self.inventario = InventarioServicio(self.repositorio)
        self.inventario.agregar(Producto("A", "Arroz", "Granos", 2.00, 2.50, 50, 5))
        self.inventario.agregar(Producto("B", "Leche", "Lácteos", 0.80, 1.00, 50, 5))
        self.inventario.agregar(Producto("C", "Cola", "Bebidas", 1.00, 1.50, 50, 5))
        self.ventas = VentaServicio(self.repositorio, self.inventario)
        self.reportes = ReporteServicio(self.repositorio)

    def tearDown(self):
        """Borra la carpeta temporal."""
        self.carpeta.cleanup()

    def vender(self, lista):
        """Confirma una venta con una lista de (codigo, cantidad)."""
        for codigo, cantidad in lista:
            self.ventas.agregar_al_carrito(codigo, cantidad)
        return self.ventas.confirmar_venta()

    def test_total_ganancia_y_top(self):
        """Caso 6: total, ganancia y top 5 correctos tras varias ventas."""
        self.vender([("A", 2), ("B", 4)])   # subtotal 9.00 -> total 10.35
        self.vender([("B", 3), ("C", 2)])   # subtotal 6.00 -> total 6.90
        self.vender([("C", 2)])             # subtotal 3.00 -> total 3.45

        self.assertEqual(len(self.reportes.ventas_del_dia()), 3)
        self.assertAlmostEqual(self.reportes.total_vendido(), 10.35 + 6.90 + 3.45, places=2)
        # ganancia: A 2*0.50 + B 7*0.20 + C 4*0.50 = 1.00 + 1.40 + 2.00
        self.assertAlmostEqual(self.reportes.ganancia(), 4.40, places=2)
        self.assertEqual(self.reportes.top_productos(), [("Leche", 7), ("Cola", 4), ("Arroz", 2)])

    def test_sin_ventas(self):
        """Sin ventas, los reportes dan cero y listas vacías."""
        self.assertEqual(self.reportes.total_vendido(), 0)
        self.assertEqual(self.reportes.ganancia(), 0)
        self.assertEqual(self.reportes.top_productos(), [])

    def test_historial_por_fechas(self):
        """El historial filtra por rango de fechas y valida el formato."""
        detalle = DetalleVenta("A", "Arroz", 1, 2.50, 2.00)
        self.repositorio.guardar_ventas([
            Venta(1, "2026-01-10T09:00:00", [detalle], 2.50, 0.38, 2.88),
            Venta(2, "2026-02-15T09:00:00", [detalle], 2.50, 0.38, 2.88),
        ])
        self.assertEqual(len(self.reportes.historial("2026-01-01", "2026-01-31")), 1)
        self.assertEqual(len(self.reportes.historial()), 2)
        with self.assertRaises(ValueError):
            self.reportes.historial("10/01/2026", None)


if __name__ == "__main__":
    unittest.main()
