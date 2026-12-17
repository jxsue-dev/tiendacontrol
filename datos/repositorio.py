"""Repositorio: lee y guarda los datos de la tienda en archivos JSON."""

import json
from pathlib import Path

from modelos.producto import Producto
from modelos.venta import Venta

# Carpeta donde está este archivo (no depende del directorio actual)
CARPETA_DATOS = Path(__file__).parent

CONFIG_POR_DEFECTO = {"nombre_tienda": "Mi Tienda", "iva": 0.15}

# Productos típicos de una tienda de barrio ecuatoriana (precios en USD).
# Leche, pan y atún quedan con stock bajo o agotado para ver las alertas.
PRODUCTOS_EJEMPLO = [
    {"codigo": "P001", "nombre": "Arroz 2 kg", "categoria": "Granos", "precio_compra": 2.10, "precio_venta": 2.60, "stock": 25, "stock_minimo": 5},
    {"codigo": "P002", "nombre": "Azúcar 2 kg", "categoria": "Granos", "precio_compra": 1.80, "precio_venta": 2.25, "stock": 18, "stock_minimo": 5},
    {"codigo": "P003", "nombre": "Aceite 1 L", "categoria": "Abarrotes", "precio_compra": 2.40, "precio_venta": 2.95, "stock": 12, "stock_minimo": 4},
    {"codigo": "P004", "nombre": "Leche entera 1 L", "categoria": "Lácteos", "precio_compra": 0.85, "precio_venta": 1.05, "stock": 3, "stock_minimo": 6},
    {"codigo": "P005", "nombre": "Pan (funda x6)", "categoria": "Panadería", "precio_compra": 0.60, "precio_venta": 0.90, "stock": 4, "stock_minimo": 8},
    {"codigo": "P006", "nombre": "Huevos (cubeta x30)", "categoria": "Abarrotes", "precio_compra": 3.80, "precio_venta": 4.50, "stock": 10, "stock_minimo": 3},
    {"codigo": "P007", "nombre": "Atún en lata 180 g", "categoria": "Enlatados", "precio_compra": 1.20, "precio_venta": 1.60, "stock": 0, "stock_minimo": 5},
    {"codigo": "P008", "nombre": "Cola 1.35 L", "categoria": "Bebidas", "precio_compra": 1.05, "precio_venta": 1.50, "stock": 20, "stock_minimo": 6},
    {"codigo": "P009", "nombre": "Agua sin gas 1 L", "categoria": "Bebidas", "precio_compra": 0.40, "precio_venta": 0.75, "stock": 30, "stock_minimo": 10},
    {"codigo": "P010", "nombre": "Fideos 400 g", "categoria": "Abarrotes", "precio_compra": 0.75, "precio_venta": 1.00, "stock": 15, "stock_minimo": 5},
    {"codigo": "P011", "nombre": "Jabón de tocador", "categoria": "Limpieza", "precio_compra": 0.55, "precio_venta": 0.85, "stock": 14, "stock_minimo": 4},
    {"codigo": "P012", "nombre": "Papel higiénico x4", "categoria": "Limpieza", "precio_compra": 1.60, "precio_venta": 2.10, "stock": 9, "stock_minimo": 3},
]


class Repositorio:
    """Lee y guarda productos, ventas y configuración en una carpeta."""

    def __init__(self, carpeta=None):
        """Usa la carpeta dada (por ejemplo, una temporal en las pruebas) o la de datos/."""
        if carpeta is None:
            carpeta = CARPETA_DATOS
        self.carpeta = Path(carpeta)
        self.ruta_productos = self.carpeta / "productos.json"
        self.ruta_ventas = self.carpeta / "ventas.json"
        self.ruta_config = self.carpeta / "config.json"

    # ----- funciones de apoyo -----

    def _leer_json(self, ruta, valor_por_defecto):
        """Lee un archivo JSON; si no existe, está vacío o dañado, devuelve el valor por defecto."""
        if not ruta.exists():
            return valor_por_defecto
        try:
            texto = ruta.read_text(encoding="utf-8")
            if texto.strip() == "":
                return valor_por_defecto
            return json.loads(texto)
        except (OSError, json.JSONDecodeError):
            self._respaldar_archivo_danado(ruta)
            return valor_por_defecto

    def _respaldar_archivo_danado(self, ruta):
        """Copia un archivo dañado a .bak para no perderlo cuando se vuelva a guardar."""
        try:
            ruta.with_suffix(".json.bak").write_bytes(ruta.read_bytes())
        except OSError:
            pass

    def _guardar_json(self, ruta, datos):
        """Guarda los datos en un archivo JSON legible."""
        self.carpeta.mkdir(parents=True, exist_ok=True)
        texto = json.dumps(datos, ensure_ascii=False, indent=2)
        ruta.write_text(texto, encoding="utf-8")

    # ----- productos -----

    def cargar_productos(self):
        """Devuelve la lista de productos guardados (lista vacía si no hay)."""
        datos = self._leer_json(self.ruta_productos, [])
        productos = []
        if not isinstance(datos, list):
            return productos
        for item in datos:
            try:
                productos.append(Producto.desde_dict(item))
            except (KeyError, ValueError, TypeError, AttributeError):
                continue  # se salta un producto mal escrito
        return productos

    def guardar_productos(self, lista):
        """Guarda la lista de productos."""
        datos = []
        for producto in lista:
            datos.append(producto.a_dict())
        self._guardar_json(self.ruta_productos, datos)

    def crear_datos_ejemplo_si_falta(self):
        """Crea productos.json con datos de ejemplo solo si todavía no existe."""
        if not self.ruta_productos.exists():
            self._guardar_json(self.ruta_productos, PRODUCTOS_EJEMPLO)
        if not self.ruta_ventas.exists():
            self._guardar_json(self.ruta_ventas, [])
        if not self.ruta_config.exists():
            self._guardar_json(self.ruta_config, CONFIG_POR_DEFECTO)

    # ----- ventas -----

    def cargar_ventas(self):
        """Devuelve la lista de ventas guardadas (lista vacía si no hay)."""
        datos = self._leer_json(self.ruta_ventas, [])
        ventas = []
        if not isinstance(datos, list):
            return ventas
        for item in datos:
            try:
                ventas.append(Venta.desde_dict(item))
            except (KeyError, ValueError, TypeError, AttributeError):
                continue
        return ventas

    def guardar_ventas(self, lista):
        """Guarda la lista de ventas."""
        datos = []
        for venta in lista:
            datos.append(venta.a_dict())
        self._guardar_json(self.ruta_ventas, datos)

    # ----- configuración -----

    def cargar_config(self):
        """Devuelve la configuración; completa con valores por defecto lo que falte."""
        datos = self._leer_json(self.ruta_config, {})
        config = dict(CONFIG_POR_DEFECTO)
        if isinstance(datos, dict):
            if "nombre_tienda" in datos:
                config["nombre_tienda"] = str(datos["nombre_tienda"])
            if "iva" in datos:
                try:
                    config["iva"] = float(datos["iva"])
                except (TypeError, ValueError):
                    pass
        return config

    def guardar_config(self, config):
        """Guarda la configuración."""
        self._guardar_json(self.ruta_config, config)
