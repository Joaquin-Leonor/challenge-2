import csv
import os
from datetime import datetime


if not os.path.exists("data"):
    os.makedirs("data")

class Usuario:
    def __init__(self, id, username, nombres, apellidos, password, rol, primer_ingreso):
        self.id = int(id)
        self.username = username.upper()
        self.nombres = nombres.upper()
        self.apellidos = apellidos.upper()
        self.password = password
        self.rol = rol.upper()
        self.primer_ingreso = str(primer_ingreso) == "True"


class Producto:
    def __init__(self, id, nombre, precio, stock, categoria, activo):
        self.id = int(id)
        self.nombre = nombre.title()
        self.precio = float(precio)
        self.stock = int(stock)
        self.categoria = categoria.title()
        self.activo = str(activo) == "True"


RUTA_USUARIOS = "data/usuarios.csv"
RUTA_PRODUCTOS = "data/productos.csv"
RUTA_FACTURAS = "data/facturas.csv"
RUTA_DETALLE = "data/detalle_facturas.csv"


def cargar_usuarios():
    lista = []

    if os.path.exists(RUTA_USUARIOS):
        with open(RUTA_USUARIOS, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                lista.append(Usuario(**row))

    return lista


def guardar_usuarios(lista):

    with open(RUTA_USUARIOS, "w", newline="", encoding="utf-8") as f:

        campos = [
            "id","username","nombres",
            "apellidos","password",
            "rol","primer_ingreso"
        ]

        writer = csv.DictWriter(f, fieldnames=campos)
        writer.writeheader()

        for u in lista:
            writer.writerow(vars(u))


def cambiar_password(usuario, lista):

    print("\nDebe cambiar su contraseña por primer ingreso")

    while True:

        p1 = input("Nueva contraseña: ")
        p2 = input("Confirmar contraseña: ")

        if p1 == "" or p2 == "":
            print("No dejar vacío")
            continue

        if p1 != p2:
            print("No coinciden")
            continue

        usuario.password = p1
        usuario.primer_ingreso = False

        guardar_usuarios(lista)

        print("Contraseña actualizada")
        break

def crear_usuario(lista):

    print("\n=== CREAR USUARIO ===")

    nombres = input("Nombres: ").strip().upper()
    apellidos = input("Apellidos: ").strip().upper()
    password = input("Contraseña temporal: ").strip()

    rol = input("Rol (CLIENTE/ADMIN): ").strip().upper()

    if rol not in ["CLIENTE", "ADMIN"]:
        rol = "CLIENTE"

    nuevo_id = max([u.id for u in lista]) + 1 if lista else 1

    siglas = "".join([a[0] for a in apellidos.split()]).upper()
    username = siglas + str(nuevo_id)

    nuevo = Usuario(
        nuevo_id,
        username,
        nombres,
        apellidos,
        password,
        rol,
        True  
    )

    lista.append(nuevo)
    guardar_usuarios(lista)

    print("Usuario creado")
    print("Username generado:", username)


def cargar_productos():
    lista = []

    if os.path.exists(RUTA_PRODUCTOS):
        with open(RUTA_PRODUCTOS, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                lista.append(Producto(**row))

    return lista


def guardar_productos(lista):

    with open(RUTA_PRODUCTOS, "w", newline="", encoding="utf-8") as f:

        campos = ["id","nombre","precio","stock","categoria","activo"]

        writer = csv.DictWriter(f, fieldnames=campos)
        writer.writeheader()

        for p in lista:
            writer.writerow(vars(p))


def ver_productos(productos):

    print("\n=== LISTA PRODUCTOS ===")

    for p in productos:

        if not p.activo:
            continue

        estado = "AGOTADO" if p.stock == 0 else p.stock

        print(
            "ID:", p.id,
            "|", p.nombre,
            "|", p.categoria,
            "| $", p.precio,
            "| Stock:", estado
        )


def agregar_producto(lista):

    print("\n=== AGREGAR PRODUCTO ===")

    nuevo_id = max([p.id for p in lista]) + 1 if lista else 1

    nombre = input("Nombre: ").title()
    precio = float(input("Precio: "))
    stock = int(input("Stock: "))
    categoria = input("Categoría: ").title()

    nuevo = Producto(
        nuevo_id,
        nombre,
        precio,
        stock,
        categoria,
        True
    )

    lista.append(nuevo)
    guardar_productos(lista)

    print("Producto agregado")

def iniciar_sesion(usuarios):

    print("\n=== iniciar sesion  ===")

    user = input("Usuario: ").upper()
    pwd = input("Contraseña: ")

    for u in usuarios:
        if u.username == user and u.password == pwd:
            print(f"\nBienvenido {u.nombres} ({u.rol})")
            return u

    print("Credenciales incorrectas")
    return None


def generar_factura(usuario, carrito, total):

    factura_id = 1

    if os.path.exists(RUTA_FACTURAS):
        with open(RUTA_FACTURAS) as f:
            factura_id += sum(1 for _ in f) - 1

    fecha = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with open(RUTA_FACTURAS, "a", newline="", encoding="utf-8") as f:

        campos = ["id_factura","id_usuario","fecha","total"]
        writer = csv.DictWriter(f, fieldnames=campos)

        if f.tell() == 0:
            writer.writeheader()

        writer.writerow({
            "id_factura": factura_id,
            "id_usuario": usuario.id,
            "fecha": fecha,
            "total": total
        })

    print("Factura generada →", factura_id)


def comprar_producto(usuario, productos):

    carrito = []

    while True:

        ver_productos(productos)

        id_buscar = int(input("\nID producto: "))
        cantidad = int(input("Cantidad: "))

        for p in productos:

            if p.id == id_buscar and p.activo:

                if cantidad > p.stock:
                    print("Stock insuficiente")
                    break

                subtotal = cantidad * p.precio

                carrito.append({
                    "id": p.id,
                    "nombre": p.nombre,
                    "cantidad": cantidad,
                    "precio": p.precio,
                    "subtotal": subtotal
                })

                print("Agregado")
                break

        if input("¿Otro? (s/n): ").lower() != "s":
            break

    total = sum(i["subtotal"] for i in carrito)

    print("TOTAL:", total)

    if input("¿Confirmar? (s/n): ").lower() != "s":
        return

    for item in carrito:
        for p in productos:
            if p.id == item["id"]:
                p.stock -= item["cantidad"]

    guardar_productos(productos)
    generar_factura(usuario, carrito, total)


def menu_admin(usuarios, productos):

    while True:

        print("\n=== MENU ADMIN ===")
        print("1. Crear usuario")
        print("2. Ver productos")
        print("3. Agregar producto")
        print("4. Salir")

        op = input("Opción: ")

        if op == "1":
            crear_usuario(usuarios)

        elif op == "2":
            ver_productos(productos)

        elif op == "3":
            agregar_producto(productos)

        elif op == "4":
            break


def menu_cliente(usuario, usuarios, productos):

    if usuario.primer_ingreso:
        cambiar_password(usuario, usuarios)

    while True:

        print("\n=== MENU CLIENTE ===")
        print("1. Ver productos")
        print("2. Comprar")
        print("3. Salir")

        op = input("Opción: ")

        if op == "1":
            ver_productos(productos)

        elif op == "2":
            comprar_producto(usuario, productos)

        elif op == "3":
            break


def main():

    usuarios = cargar_usuarios()
    productos = cargar_productos()

    while True:

        print("\n1. Iniciar sesión\nComo administrador o Como cliente")
        print("2. Salir")

        op = input("Seleccione: ")

        if op == "1":

            user = iniciar_sesion(usuarios)

            if user:

                if user.rol == "ADMIN":
                    menu_admin(usuarios, productos)
                else:
                    menu_cliente(user, usuarios, productos)

        elif op == "2":
            print("Adios muchas gracias por su compra vuelva pronto" .upper())
            break


main()
