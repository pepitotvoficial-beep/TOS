# & "C:\Program Files\qemu\qemu-system-x86_64.exe" -drive format=raw,file=tos.img

# === PUEDES CAMBIAR ESTOS TEXTOS (sin tildes ni eñes) ===
BIENVENIDA = "Bienvenido a TOS."
AYUDA = "help print info shutdown reboot"
INFO = "TOS BETA 1. Licencia MIT. Desarrollado por TGM SOFTWARE. Este OS es aun un experimento, no esta optimizado para uso real."
ERROR = "No conozco ese comando"

# === Desde aqui es el motor de TOS ===
codigo = bytearray()
marcas = {}
saltos = []

def b(*numeros):            # pone instrucciones
    codigo.extend(numeros)

def marca(nombre):          # le pone nombre a un lugar
    marcas[nombre] = len(codigo)

def salto(op, destino):     # salto corto
    b(op, 0)
    saltos.append((len(codigo) - 1, destino, 1))

def direccion(op, nombre):  # instruccion que usa una direccion
    b(op, 0, 0)
    saltos.append((len(codigo) - 2, nombre, 2))

def llamar(nombre):
    b(0xE8, 0, 0)
    saltos.append((len(codigo) - 2, nombre, 3))

def decir(nombre):
    direccion(0xBE, nombre)
    llamar("escribir")

# preparar
b(0x31,0xC0, 0x8E,0xD8, 0x8E,0xC0, 0x8E,0xD0)
b(0xBC,0x00,0x7C, 0xFC)
b(0xB8,0x03,0x00, 0xCD,0x10)          # limpiar pantalla
decir("t_hola")

marca("pedir")
decir("t_prompt")
direccion(0xBF, "buffer")
b(0x31,0xC9)                          # cuenta las letras

marca("tecla")
b(0xB4,0x00, 0xCD,0x16)               # esperar tecla
b(0x3C,0x0D); salto(0x74, "enter")
b(0x3C,0x08); salto(0x74, "borrar")
b(0x3C,0x20); salto(0x72, "tecla")
b(0x83,0xF9,0x28); salto(0x73, "tecla")   # maximo 40 letras
b(0xAA, 0x41, 0xB4,0x0E, 0xCD,0x10)   # guardar y mostrar
salto(0xEB, "tecla")

marca("borrar")
b(0x85,0xC9); salto(0x74, "tecla")
b(0x4F, 0x49)
for letra in (8, 32, 8):
    b(0xB8, letra, 0x0E, 0xCD,0x10)
salto(0xEB, "tecla")

marca("enter")
b(0xB0,0x00, 0xAA)                    # fin del comando
decir("t_linea")
direccion(0xBE, "buffer")
b(0x80,0x3C,0x00); salto(0x74, "pedir")

for nombre in ("help", "info", "shutdown", "reboot"):
    direccion(0xBF, "c_" + nombre)
    llamar("comparar")
    salto(0x74, nombre)

# print es especial: lleva texto despues
direccion(0xBF, "c_print")
b(0xB9,0x06,0x00, 0xF3,0xA6)          # comparar 6 letras
salto(0x75, "error")
llamar("escribir")
salto(0xEB, "nueva")

marca("help");  decir("t_ayuda"); salto(0xEB, "nueva")
marca("info");  decir("t_info");  salto(0xEB, "nueva")
marca("error"); decir("t_error")
marca("nueva"); decir("t_linea")
b(0xE9, 0, 0); saltos.append((len(codigo) - 2, "pedir", 3))   # volver

marca("shutdown")
b(0xB8,0x01,0x53, 0x31,0xDB, 0xCD,0x15)
b(0xB8,0x0E,0x53, 0xB9,0x02,0x01, 0xCD,0x15)
b(0xB8,0x07,0x53, 0xBB,0x01,0x00, 0xB9,0x03,0x00, 0xCD,0x15)
salto(0xEB, "nueva")

marca("reboot")
b(0xEA,0x00,0x00,0xFF,0xFF)

marca("escribir")
b(0xAC, 0x84,0xC0); salto(0x74, "fin")
b(0xB4,0x0E, 0xCD,0x10)
salto(0xEB, "escribir")
marca("fin"); b(0xC3)

marca("comparar")                     # compara lo escrito con un comando
b(0x56)
marca("otra")
b(0xAC, 0x3A,0x05); salto(0x75, "salir")
b(0x47, 0x84,0xC0); salto(0x75, "otra")
marca("salir"); b(0x5E, 0xC3)

def texto(nombre, contenido):
    marca(nombre)
    codigo.extend(contenido.encode("ascii") + b"\0")

texto("t_hola", BIENVENIDA + "\r\n")
texto("t_prompt", "TOS> ")
texto("t_linea", "\r\n")
texto("t_ayuda", AYUDA)
texto("t_info", INFO)
texto("t_error", ERROR)
for nombre in ("help", "info", "shutdown", "reboot"):
    texto("c_" + nombre, nombre)
texto("c_print", "print ")

if len(codigo) > 510:
    raise SystemExit("Los textos son muy largos, acortalos un poco")
marcas["buffer"] = 0x600 - 0x7C00     # memoria libre para lo que escribes

for lugar, destino, tipo in saltos:
    meta = marcas[destino]
    if tipo == 1:
        d = meta - (lugar + 1)
        assert -128 <= d <= 127, (destino, d)
        codigo[lugar] = d & 0xFF
    elif tipo == 2:
        codigo[lugar:lugar+2] = (0x7C00 + meta).to_bytes(2, "little")
    else:
        codigo[lugar:lugar+2] = ((meta - lugar - 2) & 0xFFFF).to_bytes(2, "little")

with open("tos.img", "wb") as archivo:
    archivo.write(codigo + bytes(510 - len(codigo)) + b"\x55\xAA")
print("Listo! TOS usa", len(codigo), "de 510 bytes")
