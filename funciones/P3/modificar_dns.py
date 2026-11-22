'''----------- OPCION MENU 6 -----------

'''

import subprocess

import funciones.P2.configuracion_red as configuracion_red # Podemos aprovechar las funciones de configuracion_red.py

def seleccionar_adaptador():
    """Permite al usuario modificar la configuración de DNS de su adaptador de red."""

    # Obtenemos la lista de adaptadores de red
    adaptadores = configuracion_red.obtener_adaptadores()

    if not adaptadores:
        print("No se encontraron adaptadores de red.")
        return

    # Mostramos los adaptadores al usuario
    print("\n--- ADAPTADORES DE RED DISPONIBLES ---")
    for i, adaptador in enumerate(adaptadores, start=1):
        print(f"{i}. {adaptador["nombre"]}")

    print("0. Volver al menú principal")

    # Solicitamos al usuario que seleccione un adaptador
    while True:
        try:
            seleccion = int(input("Selecciona un adaptador (número): ").strip())

        except ValueError:
            print("Entrada inválida. Por favor, ingrese un número.")

        if seleccion == 0:
            return None  # Volvemos al menú principal
        
        if 1 <= seleccion <= len(adaptadores):
            return adaptadores[seleccion - 1]

        print("Selección inválida. Intente nuevamente.")


def modificar_dns(adaptador, dns_primario):
    """Modifica la configuración de DNS del adaptador seleccionado."""

    print(f"Modificando DNS del adaptador {adaptador["nombre"]} a {dns_primario}...")

    comando = f'netsh interface ip set dns name="{adaptador["nombre"]}" static {dns_primario}'
    
    subprocess.run(comando, shell=True)
    print("Configuración de DNS modificada exitosamente.")

def menu_modificar_dns():
    """Muestra el menú para modificar la configuración de DNS."""

    # Obtenemos el adaptador seleccionado
    adaptador = seleccionar_adaptador()

    if not adaptador:
        return

    print(f"\n--- DNS DEL ADAPTADOR: {adaptador['nombre']} ---")

    dns_actuales = adaptador["dns"]

    if not dns_actuales:
        print("No se han encontrado servidores DNS IPv4 en este adaptador.")
        return

    for numero, dns in enumerate(dns_actuales, start=1):
        print(f"{numero}. {dns}")