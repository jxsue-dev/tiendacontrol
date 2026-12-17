"""Pruebas del servicio de ventas: stock, IVA y total."""

import tempfile
import unittest

from datos.repositorio import Repositorio
from modelos.producto import Producto
from servicios.inventario_servicio import InventarioServicio
from servicios.venta_servicio import VentaServicio


class PruebasVentas(unittest.TestCase):
    """Casos de prueba de las ventas."""

    def setUp(self):
        """Prepara un inventario con un producto de $1.00 e IVA del 15 %."""
        self.carpeta = tempfile.TemporaryDirectory()
        self.repositorio = Repositorio(self.carpeta.name)
        self.repositorio.guardar_config({"nombre_tienda": "Prueba", "iva": 0.15})
        self.inventario = InventarioServicio(self.repositorio)
        self.inventario.agregar(Producto("P1", "Pan", "Panadería", 0.60, 1.00, 10, 2))
        self.ventas = VentaServicio(self.repositorio, self.inventario)

    def tearDown(self):
        """Borra la carpeta temporal."""
        self.carpeta.cleanup()

    def test_no_vende_mas_que_el_stock(self):
        """Caso 3: pedir más unidades que el stock lanza 'Stock insuficiente'."""
        with self.assertRaisesRegex(ValueError, "Stock insuficiente"):
            self.ventas.agregar_al_carrito("P1", 11)
        # también al sumar en el carrito
        self.ventas.agregar_al_carrito("P1", 6)
        with self.assertRaisesRegex(ValueError, "Stock insuficiente"):
            self.ventas.agregar_al_carrito("P1", 5)

    def test_tres_unidades_con_iva(self):
        """Caso 4: 3 unidades a $1.00 con IVA 15 % dan $3.45 y bajan el stock en 3."""
        self.ventas.agregar_al_carrito("P1", 3)
        self.assertEqual(self.ventas.calcular_totales(), (3.00, 0.45, 3.45))
        venta = self.ventas.confirmar_venta()
        self.assertEqual(venta.total, 3.45)
        self.assertEqual(self.inventario.obtener("P1").stock, 7)
        self.assertEqual(self.ventas.carrito, [])
        self.assertEqual(len(self.repositorio.cargar_ventas()), 1)

    def test_carrito_vacio_y_cantidad_invalida(self):
        """No se confirma un carrito vacío ni se agrega cantidad 0."""
        with self.assertRaises(ValueError):
            self.ventas.confirmar_venta()
        with self.assertRaises(ValueError):
            self.ventas.agregar_al_carrito("P1", 0)

    def test_ids_incrementales(self):
        """Cada venta nueva tiene el id siguiente."""
        self.ventas.agregar_al_carrito("P1", 1)
        primera = self.ventas.confirmar_venta()
        self.ventas.agregar_al_carrito("P1", 1)
        segunda = self.ventas.confirmar_venta()
        self.assertEqual(segunda.id, primera.id + 1)

    def test_config_iva_validada(self):
        """El IVA debe estar entre 0 y 100."""
        with self.assertRaises(ValueError):
            self.ventas.guardar_config("Mi Tienda", "150")
        self.ventas.guardar_config("Mi Tienda", "12")
        self.assertEqual(self.ventas.tasa_iva(), 0.12)


if __name__ == "__main__":
    unittest.main()
