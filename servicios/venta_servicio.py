"""Servicio de ventas: carrito, IVA, total y confirmación de la venta."""

from datetime import datetime

from modelos.venta import DetalleVenta, Venta


class VentaServicio:
    """Reglas del negocio para armar y confirmar una venta."""

    def __init__(self, repositorio, inventario):
        """Recibe el repositorio y el servicio de inventario (para consultar y descontar stock)."""
        self.repositorio = repositorio
        self.inventario = inventario
        self.carrito = []  # lista de DetalleVenta

    # ----- configuración (nombre de la tienda e IVA) -----

    def obtener_config(self):
        """Devuelve la configuración actual de la tienda."""
        return self.repositorio.cargar_config()

    def tasa_iva(self):
        """Devuelve el IVA como fracción (0.15 = 15 %)."""
        return self.obtener_config()["iva"]

    def guardar_config(self, nombre_tienda, iva_porcentaje):
        """Valida y guarda el nombre de la tienda y el IVA en porcentaje (0 a 100)."""
        nombre_tienda = str(nombre_tienda).strip()
        if nombre_tienda == "":
            raise ValueError("El nombre de la tienda no puede estar vacío.")
        try:
            porcentaje = float(str(iva_porcentaje).replace(",", "."))
        except ValueError:
            raise ValueError("El IVA debe ser un número.")
        if porcentaje < 0 or porcentaje > 100:
            raise ValueError("El IVA debe estar entre 0 y 100.")
        config = {"nombre_tienda": nombre_tienda, "iva": round(porcentaje / 100, 4)}
        self.repositorio.guardar_config(config)
        return config

    # ----- carrito -----

    def _buscar_en_carrito(self, codigo):
        """Devuelve el detalle del carrito con ese código, o None."""
        for detalle in self.carrito:
            if detalle.codigo == codigo:
                return detalle
        return None

    def agregar_al_carrito(self, codigo, cantidad):
        """Agrega un producto al carrito validando la cantidad y el stock."""
        try:
            cantidad = int(cantidad)
        except (TypeError, ValueError):
            raise ValueError("La cantidad debe ser un número entero.")
        if cantidad <= 0:
            raise ValueError("La cantidad debe ser mayor que 0.")
        producto = self.inventario.obtener(codigo)
        if producto is None:
            raise ValueError("El producto no existe.")

        detalle = self._buscar_en_carrito(producto.codigo)
        cantidad_en_carrito = 0
        if detalle is not None:
            cantidad_en_carrito = detalle.cantidad
        if cantidad_en_carrito + cantidad > producto.stock:
            raise ValueError(f"Stock insuficiente de {producto.nombre}")

        if detalle is not None:
            detalle.cantidad = detalle.cantidad + cantidad
        else:
            self.carrito.append(DetalleVenta(
                codigo=producto.codigo,
                nombre=producto.nombre,
                cantidad=cantidad,
                precio_unitario=producto.precio_venta,
                costo_unitario=producto.precio_compra,
            ))

    def quitar_del_carrito(self, codigo):
        """Quita un producto del carrito."""
        detalle = self._buscar_en_carrito(codigo)
        if detalle is not None:
            self.carrito.remove(detalle)

    def vaciar_carrito(self):
        """Deja el carrito vacío."""
        self.carrito = []

    def calcular_totales(self):
        """Devuelve (subtotal, iva, total) del carrito, con 2 decimales."""
        subtotal = 0.0
        for detalle in self.carrito:
            subtotal = subtotal + detalle.cantidad * detalle.precio_unitario
        subtotal = round(subtotal, 2)
        iva = round(subtotal * self.tasa_iva(), 2)
        total = round(subtotal + iva, 2)
        return subtotal, iva, total

    # ----- confirmar -----

    def confirmar_venta(self):
        """Descuenta el stock, guarda la venta, vacía el carrito y devuelve la Venta."""
        if len(self.carrito) == 0:
            raise ValueError("El carrito está vacío.")

        # Se vuelve a validar todo antes de tocar el inventario
        for detalle in self.carrito:
            producto = self.inventario.obtener(detalle.codigo)
            if producto is None:
                raise ValueError(f"El producto {detalle.nombre} ya no existe.")
            if detalle.cantidad > producto.stock:
                raise ValueError(f"Stock insuficiente de {producto.nombre}")

        for detalle in self.carrito:
            self.inventario.descontar_stock(detalle.codigo, detalle.cantidad)

        subtotal, iva, total = self.calcular_totales()
        ventas = self.repositorio.cargar_ventas()
        nuevo_id = 1
        for venta_anterior in ventas:
            if venta_anterior.id >= nuevo_id:
                nuevo_id = venta_anterior.id + 1

        venta = Venta(
            id=nuevo_id,
            fecha_hora=datetime.now().isoformat(timespec="seconds"),
            detalles=list(self.carrito),
            subtotal=subtotal,
            iva=iva,
            total=total,
        )
        ventas.append(venta)
        self.repositorio.guardar_ventas(ventas)
        self.vaciar_carrito()
        return venta
