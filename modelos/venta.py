"""Modelos Venta y DetalleVenta: una venta y cada línea de la venta."""

from dataclasses import dataclass, field


@dataclass
class DetalleVenta:
    """Una línea de la venta: un producto, su cantidad y sus precios."""

    codigo: str
    nombre: str
    cantidad: int
    precio_unitario: float
    costo_unitario: float

    def subtotal(self):
        """Devuelve cantidad por precio unitario, con 2 decimales."""
        return round(self.cantidad * self.precio_unitario, 2)

    def a_dict(self):
        """Convierte el detalle en un diccionario."""
        return {
            "codigo": self.codigo,
            "nombre": self.nombre,
            "cantidad": self.cantidad,
            "precio_unitario": self.precio_unitario,
            "costo_unitario": self.costo_unitario,
        }

    @classmethod
    def desde_dict(cls, datos):
        """Crea un detalle a partir de un diccionario."""
        return cls(
            codigo=str(datos["codigo"]),
            nombre=str(datos["nombre"]),
            cantidad=int(datos["cantidad"]),
            precio_unitario=float(datos["precio_unitario"]),
            costo_unitario=float(datos["costo_unitario"]),
        )


@dataclass
class Venta:
    """Una venta confirmada con sus detalles y totales."""

    id: int
    fecha_hora: str
    detalles: list = field(default_factory=list)
    subtotal: float = 0.0
    iva: float = 0.0
    total: float = 0.0

    def a_dict(self):
        """Convierte la venta (con sus detalles) en un diccionario."""
        lista_detalles = []
        for detalle in self.detalles:
            lista_detalles.append(detalle.a_dict())
        return {
            "id": self.id,
            "fecha_hora": self.fecha_hora,
            "detalles": lista_detalles,
            "subtotal": self.subtotal,
            "iva": self.iva,
            "total": self.total,
        }

    @classmethod
    def desde_dict(cls, datos):
        """Crea una venta a partir de un diccionario."""
        detalles = []
        for datos_detalle in datos.get("detalles", []):
            detalles.append(DetalleVenta.desde_dict(datos_detalle))
        return cls(
            id=int(datos["id"]),
            fecha_hora=str(datos["fecha_hora"]),
            detalles=detalles,
            subtotal=float(datos.get("subtotal", 0)),
            iva=float(datos.get("iva", 0)),
            total=float(datos.get("total", 0)),
        )
