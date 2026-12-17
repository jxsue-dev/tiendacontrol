# TiendaControl

Sistema de inventario y ventas para tiendas de barrio, desarrollado en Python con interfaz gráfica tkinter.

| | |
|---|---|
| **Universidad** | Universidad Internacional del Ecuador (UIDE) |
| **Asignatura** | Lógica de Programación |
| **Proyecto** | Proyecto integrador: El impacto de las nuevas tecnologías en la sociedad |
| **Integrante** | Josue Romero |
| **Fecha** | 15 de diciembre de 2026 |

## Objetivo del sistema

Ayudar a las tiendas de barrio a controlar su inventario, registrar ventas y conocer sus ganancias con una herramienta gratuita, sencilla y que funciona sin internet. Así dejan de depender del cuaderno y pueden competir mejor con las cadenas que ya usan tecnología.

## Funcionalidades

- **Inventario:** agregar, editar, eliminar y buscar productos (código, nombre, categoría, precio de compra, precio de venta, stock y stock mínimo), con validaciones de datos.
- **Nueva venta:** armar un carrito, validar que haya stock suficiente, calcular subtotal, IVA (configurable, 15 % por defecto) y total, y descontar el inventario automáticamente.
- **Alertas:** lista de productos agotados (rojo) y con stock bajo (amarillo).
- **Reportes:** total vendido hoy, ganancia del día, los 5 productos más vendidos e historial de ventas por fecha.
- **Configuración:** nombre de la tienda y porcentaje de IVA.
- **Guardado automático** en archivos JSON.

## Requisitos e instalación

- Python 3.10 o superior (tkinter viene incluido en el instalador oficial de Windows y macOS).
- No necesita librerías externas.

```bash
git clone https://github.com/jxsue-dev/tiendacontrol.git
cd tiendacontrol
python main.py
```

En Windows, si el comando `python` no se reconoce, use `py main.py`. La primera vez se crean en `datos/` los archivos JSON con 12 productos de ejemplo.

Para ejecutar las pruebas (en Windows también `py -m unittest discover tests`):

```bash
python -m unittest discover tests
```

## Estructura del proyecto

```text
tiendacontrol/
├── main.py            # punto de entrada
├── ui/                # interfaz gráfica (tkinter)
├── servicios/         # lógica del negocio: inventario, ventas, reportes
├── modelos/           # clases Producto, Venta, DetalleVenta
├── datos/             # repositorio y archivos JSON
├── tests/             # pruebas unitarias
└── docs/diagramas/    # diagramas del proyecto
```

## Diagramas

| Casos de uso | Flujo de venta | Arquitectura |
|---|---|---|
| ![Casos de uso](docs/diagramas/casos_de_uso.png) | ![Flujo de venta](docs/diagramas/flujo_venta.png) | ![Arquitectura](docs/diagramas/arquitectura.png) |

## Relación con el impacto tecnológico

En Ecuador cierran alrededor de 11 tiendas de barrio por día (NielsenIQ, 2025), mientras las cadenas de descuento crecen apoyadas en sistemas informáticos. TiendaControl busca acercar a los pequeños negocios parte de esa información (qué se vende, qué se acaba y cuánto se gana) sin costo ni conexión a internet.

## Limitaciones

No emite facturas electrónicas del SRI, funciona solo en computadora, guarda los datos localmente en JSON y no tiene usuarios con contraseña.
