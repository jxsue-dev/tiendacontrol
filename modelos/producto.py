"""Modelo Producto: un artículo del inventario de la tienda."""

from dataclasses import dataclass, asdict


@dataclass
class Producto:
    """Representa un producto con sus precios y su stock."""

    codigo: str
    nombre: str
    categoria: str
    precio_compra: float
    precio_venta: float
    stock: int
    stock_minimo: int

    def a_dict(self):
        """Convierte el producto en un diccionario para guardarlo en JSON."""
        return asdict(self)

    @classmethod
    def desde_dict(cls, datos):
        """Crea un producto a partir de un diccionario leído del JSON."""
        return cls(
            codigo=str(datos["codigo"]),
            nombre=str(datos["nombre"]),
            categoria=str(datos.get("categoria", "")),
            precio_compra=float(datos["precio_compra"]),
            precio_venta=float(datos["precio_venta"]),
            stock=int(datos["stock"]),
            stock_minimo=int(datos["stock_minimo"]),
        )

    def estado(self):
        """Devuelve 'agotado', 'bajo' o 'normal' según el stock."""
        if self.stock == 0:
            return "agotado"
        elif self.stock <= self.stock_minimo:
            return "bajo"
        else:
            return "normal"
