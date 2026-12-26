TOS 1 (beta)

Un mini sistema operativo hecho desde cero.
Arranca sin Windows, en x86 con BIOS (modo real de 16 bits).
Creado por: TGM (con ayuda de Claude, una IA)

COMANDOS
  help       muestra los comandos
  print ...  escribe lo que pongas después
  info       información de TOS
  shutdown   apaga
  reboot     reinicia

CÓMO PROBARLO
Necesitas Python y QEMU.
  1. python crear.py
  2. qemu-system-x86_64 -drive format=raw,file=mios.img

En Windows PowerShell, el paso 2 es:
  & "C:\Program Files\qemu\qemu-system-x86_64.exe" -drive format=raw,file=mios.img

LIMITACIONES
  - No guarda archivos.
  - Los comandos van en minúsculas.
  - No funciona con arranque UEFI puro.
  - Es una beta: recomendado probarlo solo en QEMU.
