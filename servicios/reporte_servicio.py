"""Servicio de reportes: ventas del día, total vendido, ganancia, top e historial."""

from datetime import date


def texto_fecha(fecha):
    """Devuelve la fecha como texto AAAA-MM-DD. Acepta None (hoy), un date o un texto."""
    if fecha is None:
        return date.today().isoformat()
    if isinstance(fecha, date):
        return fecha.isoformat()
    try:
        return date.fromisoformat(str(fecha).strip()).isoformat()
    except ValueError:
        raise ValueError(f"Fecha inválida: '{fecha}'. Use el formato AAAA-MM-DD.")


class ReporteServicio:
    """Calcula los reportes a partir de las ventas guardadas."""

    def __init__(self, repositorio):
        """Recibe el repositorio de donde se leen las ventas."""
        self.repositorio = repositorio

    def ventas_del_dia(self, fecha=None):
        """Devuelve las ventas de una fecha (por defecto, hoy)."""
        dia = texto_fecha(fecha)
        resultado = []
        for venta in self.repositorio.cargar_ventas():
            if venta.fecha_hora[:10] == dia:
                resultado.append(venta)
        return resultado

    def total_vendido(self, fecha=None):
        """Suma el total (con IVA) de las ventas de una fecha."""
        total = 0.0
        for venta in self.ventas_del_dia(fecha):
            total = total + venta.total
        return round(total, 2)

    def ganancia(self, fecha=None):
        """Suma (precio de venta - costo) x cantidad de las ventas de una fecha, sin IVA."""
        ganancia = 0.0
        for venta in self.ventas_del_dia(fecha):
            for detalle in venta.detalles:
                ganancia = ganancia + (detalle.precio_unitario - detalle.costo_unitario) * detalle.cantidad
        return round(ganancia, 2)

    def top_productos(self, n=5):
        """Devuelve [(nombre, unidades)] de los n productos más vendidos, de mayor a menor."""
        unidades_por_producto = {}
        for venta in self.repositorio.cargar_ventas():
            for detalle in venta.detalles:
                if detalle.nombre in unidades_por_producto:
                    unidades_por_producto[detalle.nombre] += detalle.cantidad
                else:
                    unidades_por_producto[detalle.nombre] = detalle.cantidad
        lista = list(unidades_por_producto.items())
        lista.sort(key=lambda par: par[1], reverse=True)
        return lista[:n]

    def historial(self, desde=None, hasta=None):
        """Devuelve las ventas entre dos fechas (incluidas). Si falta una, no se limita por ese lado."""
        texto_desde = None
        texto_hasta = None
        if desde is not None and str(desde).strip() != "":
            texto_desde = texto_fecha(desde)
        if hasta is not None and str(hasta).strip() != "":
            texto_hasta = texto_fecha(hasta)
        if texto_desde is not None and texto_hasta is not None and texto_desde > texto_hasta:
            raise ValueError("La fecha 'desde' no puede ser mayor que la fecha 'hasta'.")

        resultado = []
        for venta in self.repositorio.cargar_ventas():
            dia = venta.fecha_hora[:10]
            if texto_desde is not None and dia < texto_desde:
                continue
            if texto_hasta is not None and dia > texto_hasta:
                continue
            resultado.append(venta)
        return resultado
