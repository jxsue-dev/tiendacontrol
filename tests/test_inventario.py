"""Pruebas del servicio de inventario y de la persistencia en JSON."""

import tempfile
import unittest

from datos.repositorio import Repositorio
from modelos.producto import Producto
from servicios.inventario_servicio import InventarioServicio


def producto_prueba(codigo="A1", precio_compra=0.50, precio_venta=1.00, stock=10, stock_minimo=2):
    """Crea un producto sencillo para las pruebas."""
    return Producto(codigo, "Producto " + codigo, "Prueba", precio_compra, precio_venta, stock, stock_minimo)


class PruebasInventario(unittest.TestCase):
    """Casos de prueba del inventario."""

    def setUp(self):
        """Crea un repositorio en una carpeta temporal para cada prueba."""
        self.carpeta = tempfile.TemporaryDirectory()
        self.repositorio = Repositorio(self.carpeta.name)
        self.inventario = InventarioServicio(self.repositorio)

    def tearDown(self):
        """Borra la carpeta temporal."""
        self.carpeta.cleanup()

    def test_rechaza_codigo_repetido(self):
        """Caso 1: no se puede agregar dos productos con el mismo código."""
        self.inventario.agregar(producto_prueba("A1"))
        with self.assertRaises(ValueError):
            self.inventario.agregar(producto_prueba("A1"))

    def test_rechaza_precio_venta_menor_o_igual(self):
        """Caso 2: el precio de venta debe ser mayor que el de compra."""
        with self.assertRaises(ValueError):
            self.inventario.agregar(producto_prueba("B1", precio_compra=1.00, precio_venta=0.80))
        with self.assertRaises(ValueError):
            self.inventario.agregar(producto_prueba("B2", precio_compra=1.00, precio_venta=1.00))

    def test_rechaza_datos_vacios_y_negativos(self):
        """Código vacío, precios en cero y stock negativo se rechazan."""
        with self.assertRaises(ValueError):
            self.inventario.agregar(producto_prueba(""))
        with self.assertRaises(ValueError):
            self.inventario.agregar(producto_prueba("C1", precio_compra=0))
        with self.assertRaises(ValueError):
            self.inventario.agregar(producto_prueba("C2", stock=-1))

    def test_producto_en_alerta(self):
        """Caso 5: un producto con stock <= mínimo aparece en las alertas (agotados primero)."""
        self.inventario.agregar(producto_prueba("N1", stock=10, stock_minimo=2))
        self.inventario.agregar(producto_prueba("B1", stock=2, stock_minimo=2))
        self.inventario.agregar(producto_prueba("X1", stock=0, stock_minimo=2))
        codigos = []
        for producto in self.inventario.productos_en_alerta():
            codigos.append(producto.codigo)
        self.assertEqual(codigos, ["X1", "B1"])

    def test_buscar_editar_eliminar(self):
        """Buscar sin mayúsculas, editar y eliminar funcionan."""
        self.inventario.agregar(producto_prueba("A1"))
        self.assertEqual(len(self.inventario.buscar("producto a1")), 1)
        self.inventario.editar("A1", {"nombre": "Arroz", "stock": "7"})
        self.assertEqual(self.inventario.obtener("A1").nombre, "Arroz")
        self.assertEqual(self.inventario.obtener("A1").stock, 7)
        self.inventario.eliminar("A1")
        self.assertIsNone(self.inventario.obtener("A1"))

    def test_datos_persisten(self):
        """Caso 7: lo guardado se vuelve a cargar con un repositorio nuevo."""
        self.inventario.agregar(producto_prueba("A1"))
        self.inventario.agregar(producto_prueba("A2", stock=3))
        repositorio_nuevo = Repositorio(self.carpeta.name)
        self.assertEqual(repositorio_nuevo.cargar_productos(), self.inventario.listar())

    def test_archivo_danado_no_rompe(self):
        """Un JSON dañado devuelve una lista vacía y la configuración por defecto."""
        self.repositorio.ruta_productos.write_text("{esto no es json", encoding="utf-8")
        self.repositorio.ruta_config.write_text("", encoding="utf-8")
        self.assertEqual(self.repositorio.cargar_productos(), [])
        self.assertEqual(self.repositorio.cargar_config(), {"nombre_tienda": "Mi Tienda", "iva": 0.15})


if __name__ == "__main__":
    unittest.main()
