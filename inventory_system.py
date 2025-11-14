# ===============================================
# SISTEMA DE GESTIÓN DE INVENTARIOS (FERRETERÍA)
# ===============================================
# Autor: William Villa
# Descripción: Sistema interactivo de inventarios
# con árbol binario, lista enlazada y grafo.
# Todos los textos y comentarios están en español.
# ===============================================

import os

# -----------------------------
# Clase Producto
# -----------------------------
class Producto:
    def __init__(self, codigo, nombre, cantidad, min_stock):
        self.codigo = codigo
        self.nombre = nombre
        self.cantidad = int(cantidad)
        self.min_stock = int(min_stock)

# -----------------------------
# Nodo del Árbol Binario
# -----------------------------
class NodoProducto:
    def __init__(self, producto):
        self.producto = producto
        self.izq = None
        self.der = None

# -----------------------------
# Árbol Binario de Productos
# -----------------------------
class ArbolProductos:
    def __init__(self):
        self.raiz = None

    def insertar(self, producto):
        def _insertar(nodo, producto):
            if nodo is None:
                return NodoProducto(producto)
            if producto.codigo < nodo.producto.codigo:
                nodo.izq = _insertar(nodo.izq, producto)
            elif producto.codigo > nodo.producto.codigo:
                nodo.der = _insertar(nodo.der, producto)
            return nodo
        self.raiz = _insertar(self.raiz, producto)

    def buscar(self, codigo):
        def _buscar(nodo, codigo):
            if nodo is None:
                return None
            if nodo.producto.codigo == codigo:
                return nodo.producto
            if codigo < nodo.producto.codigo:
                return _buscar(nodo.izq, codigo)
            else:
                return _buscar(nodo.der, codigo)
        return _buscar(self.raiz, codigo)

    def inorder(self):
        resultado = []
        def _inorder(nodo):
            if nodo:
                _inorder(nodo.izq)
                resultado.append(nodo.producto)
                _inorder(nodo.der)
        _inorder(self.raiz)
        return resultado

# -----------------------------
# Lista Enlazada de Movimientos
# -----------------------------
class NodoMovimiento:
    def __init__(self, movimiento):
        self.movimiento = movimiento
        self.sig = None

class ListaMovimientos:
    def __init__(self):
        self.cabeza = None

    def agregar(self, movimiento):
        nuevo = NodoMovimiento(movimiento)
        if not self.cabeza:
            self.cabeza = nuevo
        else:
            actual = self.cabeza
            while actual.sig:
                actual = actual.sig
            actual.sig = nuevo

    def mostrar(self):
        actual = self.cabeza
        while actual:
            print(f"{actual.movimiento['codigo']} | {actual.movimiento['tipo']} | {actual.movimiento['cantidad']} | {actual.movimiento['detalle']}")
            actual = actual.sig

# -----------------------------
# Grafo simple (proveedores y bodegas)
# -----------------------------
class Grafo:
    def __init__(self):
        self.relaciones = {}

    def agregar_relacion(self, origen, destino, tipo):
        if origen not in self.relaciones:
            self.relaciones[origen] = []
        self.relaciones[origen].append((destino, tipo))

    def mostrar(self):
        for origen, destinos in self.relaciones.items():
            for destino, tipo in destinos:
                print(f"{origen} -[{tipo}]-> {destino}")

# -----------------------------
# Cargar y guardar datos
# -----------------------------
def cargar_productos(arbol):
    if not os.path.exists("productos.txt"):
        return
    with open("productos.txt", "r") as f:
        for linea in f:
            codigo, nombre, cantidad, min_stock = linea.strip().split(",")
            arbol.insertar(Producto(codigo, nombre, cantidad, min_stock))

def importar_productos_desde_archivo(arbol, filepath):
    """Importa productos desde un archivo .txt con formato:
    codigo,nombre,cantidad,min_stock
    Devuelve (cantidad_importada, lista_errores).
    """
    if not os.path.exists(filepath):
        return 0, [f"Archivo no encontrado: {filepath}"]
    cargados = 0
    errores = []
    with open(filepath, "r", encoding="utf-8") as f:
        for idx, linea in enumerate(f, start=1):
            linea = linea.strip()
            if not linea:
                continue
            partes = [p.strip() for p in linea.split(",")]
            if len(partes) != 4:
                errores.append(f"L{idx}: formato inválido -> '{linea}'")
                continue
            codigo, nombre, cantidad, min_stock = partes
            try:
                arbol.insertar(Producto(codigo, nombre, cantidad, min_stock))
                cargados += 1
            except Exception as e:
                errores.append(f"L{idx}: {e}")
    return cargados, errores

def guardar_productos(arbol):
    with open("productos.txt", "w") as f:
        for p in arbol.inorder():
            f.write(f"{p.codigo},{p.nombre},{p.cantidad},{p.min_stock}\n")

def cargar_movimientos(lista):
    if not os.path.exists("movimientos.txt"):
        return
    with open("movimientos.txt", "r") as f:
        for linea in f:
            codigo, tipo, cantidad, detalle = linea.strip().split(",")
            lista.agregar({"codigo": codigo, "tipo": tipo, "cantidad": int(cantidad), "detalle": detalle})

def guardar_movimientos(lista):
    with open("movimientos.txt", "w") as f:
        actual = lista.cabeza
        while actual:
            m = actual.movimiento
            f.write(f"{m['codigo']},{m['tipo']},{m['cantidad']},{m['detalle']}\n")
            actual = actual.sig

# -----------------------------
# Menú principal
# -----------------------------
def menu():
    arbol = ArbolProductos()
    lista = ListaMovimientos()
    grafo = Grafo()

    # Cargar movimientos (si existen)
    cargar_movimientos(lista)

    # Preguntar al inicio si el usuario desea importar un archivo .txt con productos
    print("\n¿Desea importar un archivo .txt con productos para cargar su inventario? (s/n)")
    resp_import = input("> ").strip()
    if resp_import.lower().startswith("s"):
        ruta = input("Ruta al archivo .txt (ej: C:\\ruta\\archivo.txt o archivo.txt): ").strip()
        if os.path.exists(ruta):
            accion = input("¿Desea sobrescribir el inventario actual? (s para sobrescribir / n para agregar): ").strip()
            if accion.lower().startswith("s"):
                arbol = ArbolProductos()
            cargados, errores = importar_productos_desde_archivo(arbol, ruta)
            if cargados:
                guardar_productos(arbol)
                print(f"✅ {cargados} productos importados desde '{ruta}'.")
            else:
                print("⚠ No se importó ningún producto desde el archivo.")
            if errores:
                print("Se encontraron errores al importar:")
                for e in errores:
                    print(f" - {e}")
        else:
            print("❌ Archivo no encontrado. Se cargará el inventario por defecto si existe.")
            cargar_productos(arbol)
    else:
        cargar_productos(arbol)

    # Relaciones del grafo (ejemplo fijo)
    grafo.agregar_relacion("Proveedor A", "Bodega Central", "suministra")
    grafo.agregar_relacion("Proveedor B", "Bodega Norte", "suministra")
    grafo.agregar_relacion("Bodega Central", "Proveedor A", "recibe_de")

    while True:
        print("\n=== SISTEMA DE GESTIÓN DE INVENTARIOS ===")
        print("1. Agregar producto")
        print("2. Eliminar producto")
        print("3. Registrar movimiento (entrada/salida)")
        print("4. Mostrar inventario")
        print("5. Consultar producto")
        print("6. Mostrar movimientos")
        print("7. Reporte de producto")
        print("8. Productos con stock bajo")
        print("9. Grafo de proveedores y bodegas")
        print("0. Salir")

        opcion = input("Seleccione una opción: ")

        if opcion == "1":
            codigo = input("Código: ")
            nombre = input("Nombre: ")
            cantidad = int(input("Cantidad: "))
            min_stock = int(input("Stock mínimo: "))
            arbol.insertar(Producto(codigo, nombre, cantidad, min_stock))
            guardar_productos(arbol)
            print("✅ Producto agregado correctamente.")

        elif opcion == "2":
            codigo = input("Código del producto a eliminar: ")
            # (simplificado) No se implementa eliminación en árbol
            print("⚠ Eliminación no implementada en esta versión.")

        elif opcion == "3":
            codigo = input("Código del producto: ")
            tipo = input("Tipo (entrada/salida): ")
            cantidad = int(input("Cantidad: "))
            detalle = input("Detalle: ")
            p = arbol.buscar(codigo)
            if not p:
                print("❌ Producto no encontrado.")
            else:
                if tipo == "entrada":
                    p.cantidad += cantidad
                elif tipo == "salida":
                    p.cantidad -= cantidad
                lista.agregar({"codigo": codigo, "tipo": tipo, "cantidad": cantidad, "detalle": detalle})
                guardar_productos(arbol)
                guardar_movimientos(lista)
                print("✅ Movimiento registrado.")

        elif opcion == "4":
            print("\n=== INVENTARIO ===")
            for p in arbol.inorder():
                print(f"{p.codigo} | {p.nombre} | Cantidad: {p.cantidad} | Mínimo: {p.min_stock}")

        elif opcion == "5":
            codigo = input("Código del producto: ")
            p = arbol.buscar(codigo)
            if p:
                print(f"{p.codigo} - {p.nombre} | Cantidad: {p.cantidad} | Mínimo: {p.min_stock}")
            else:
                print("❌ Producto no encontrado.")

        elif opcion == "6":
            print("\n=== MOVIMIENTOS ===")
            lista.mostrar()

        elif opcion == "7":
            codigo = input("Código del producto: ")
            p = arbol.buscar(codigo)
            if not p:
                print("❌ Producto no encontrado.")
            else:
                print(f"\n=== REPORTE DEL PRODUCTO {p.codigo} ===")
                print(f"Nombre: {p.nombre}")
                print(f"Cantidad actual: {p.cantidad} (mínimo {p.min_stock})")
                print("Movimientos:")
                actual = lista.cabeza
                while actual:
                    m = actual.movimiento
                    if m['codigo'] == p.codigo:
                        print(f" - {m['tipo']} | {m['cantidad']} | {m['detalle']}")
                    actual = actual.sig

        elif opcion == "8":
            print("\n=== PRODUCTOS CON STOCK BAJO ===")
            for p in arbol.inorder():
                if p.cantidad < p.min_stock:
                    print(f"{p.codigo} | {p.nombre} | Cantidad: {p.cantidad} (mínimo {p.min_stock})")

        elif opcion == "9":
            print("\n=== GRAFO DE PROVEEDORES Y BODEGAS ===")
            grafo.mostrar()

        elif opcion == "0":
            print("👋 Saliendo del sistema...")
            break

        else:
            print("Opción inválida. Intente de nuevo.")

if __name__ == "__main__":
    menu()
