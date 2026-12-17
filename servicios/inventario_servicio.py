"""Servicio de inventario: agregar, editar, eliminar, buscar y alertas."""

from modelos.producto import Producto


def _texto_a_decimal(texto, nombre_campo):
    """Convierte un texto a número decimal o lanza ValueError con un mensaje claro."""
    try:
        return float(str(texto).replace(",", "."))
    except ValueError:
        raise ValueError(f"El {nombre_campo} debe ser un número.")


def _texto_a_entero(texto, nombre_campo):
    """Convierte un texto a número entero o lanza ValueError con un mensaje claro."""
    try:
        return int(str(texto).strip())
    except ValueError:
        raise ValueError(f"El {nombre_campo} debe ser un número entero.")


class InventarioServicio:
    """Reglas del negocio para manejar los productos de la tienda."""

    def __init__(self, repositorio):
        """Recibe el repositorio y carga los productos guardados."""
        self.repositorio = repositorio
        self.productos = repositorio.cargar_productos()

    def _guardar(self):
        """Guarda la lista de productos en el repositorio."""
        self.repositorio.guardar_productos(self.productos)

    def producto_desde_formulario(self, datos):
        """Crea un Producto a partir de los textos de un formulario (convierte números)."""
        return Producto(
            codigo=str(datos.get("codigo", "")).strip(),
            nombre=str(datos.get("nombre", "")).strip(),
            categoria=str(datos.get("categoria", "")).strip(),
            precio_compra=_texto_a_decimal(datos.get("precio_compra", ""), "precio de compra"),
            precio_venta=_texto_a_decimal(datos.get("precio_venta", ""), "precio de venta"),
            stock=_texto_a_entero(datos.get("stock", ""), "stock"),
            stock_minimo=_texto_a_entero(datos.get("stock_minimo", ""), "stock mínimo"),
        )

    def validar(self, producto):
        """Revisa que el producto tenga datos correctos; si no, lanza ValueError."""
        if producto.codigo.strip() == "":
            raise ValueError("El código no puede estar vacío.")
        if producto.nombre.strip() == "":
            raise ValueError("El nombre no puede estar vacío.")
        if producto.precio_compra <= 0 or producto.precio_venta <= 0:
            raise ValueError("Los precios deben ser mayores que 0.")
        if producto.precio_venta <= producto.precio_compra:
            raise ValueError("El precio de venta debe ser mayor que el precio de compra.")
        if not isinstance(producto.stock, int) or producto.stock < 0:
            raise ValueError("El stock debe ser un número entero mayor o igual a 0.")
        if not isinstance(producto.stock_minimo, int) or producto.stock_minimo < 0:
            raise ValueError("El stock mínimo debe ser un número entero mayor o igual a 0.")

    def listar(self):
        """Devuelve todos los productos."""
        return list(self.productos)

    def obtener(self, codigo):
        """Devuelve el producto con ese código, o None si no existe."""
        for producto in self.productos:
            if producto.codigo.lower() == str(codigo).strip().lower():
                return producto
        return None

    def agregar(self, producto):
        """Agrega un producto nuevo después de validarlo."""
        producto.codigo = producto.codigo.strip()
        producto.nombre = producto.nombre.strip()
        self.validar(producto)
        if self.obtener(producto.codigo) is not None:
            raise ValueError(f"Ya existe un producto con el código {producto.codigo}.")
        producto.precio_compra = round(producto.precio_compra, 2)
        producto.precio_venta = round(producto.precio_venta, 2)
        self.productos.append(producto)
        self._guardar()

    def editar(self, codigo, datos):
        """Cambia los datos de un producto (el código no cambia). datos es un diccionario."""
        producto = self.obtener(codigo)
        if producto is None:
            raise ValueError(f"No existe el producto con código {codigo}.")
        datos_completos = producto.a_dict()
        for clave in datos:
            if clave != "codigo":
                datos_completos[clave] = datos[clave]
        nuevo = self.producto_desde_formulario(datos_completos)
        self.validar(nuevo)
        producto.nombre = nuevo.nombre
        producto.categoria = nuevo.categoria
        producto.precio_compra = round(nuevo.precio_compra, 2)
        producto.precio_venta = round(nuevo.precio_venta, 2)
        producto.stock = nuevo.stock
        producto.stock_minimo = nuevo.stock_minimo
        self._guardar()

    def eliminar(self, codigo):
        """Elimina el producto con ese código."""
        producto = self.obtener(codigo)
        if producto is None:
            raise ValueError(f"No existe el producto con código {codigo}.")
        self.productos.remove(producto)
        self._guardar()

    def descontar_stock(self, codigo, cantidad):
        """Resta unidades del stock de un producto (se usa al confirmar una venta)."""
        producto = self.obtener(codigo)
        if producto is None:
            raise ValueError(f"No existe el producto con código {codigo}.")
        if cantidad > producto.stock:
            raise ValueError(f"Stock insuficiente de {producto.nombre}")
        producto.stock = producto.stock - cantidad
        self._guardar()

    def buscar(self, texto):
        """Busca productos por código o nombre, sin distinguir mayúsculas."""
        texto = texto.strip().lower()
        if texto == "":
            return self.listar()
        encontrados = []
        for producto in self.productos:
            if texto in producto.codigo.lower() or texto in producto.nombre.lower():
                encontrados.append(producto)
        return encontrados

    def productos_en_alerta(self):
        """Devuelve primero los productos agotados y después los de stock bajo."""
        agotados = []
        bajos = []
        for producto in self.productos:
            estado = producto.estado()
            if estado == "agotado":
                agotados.append(producto)
            elif estado == "bajo":
                bajos.append(producto)
        return agotados + bajos
