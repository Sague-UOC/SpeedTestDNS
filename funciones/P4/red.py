'''----------- OPCION MENU 7 -----------

'''

import subprocess
from ipaddress import IPv4Address, ip_address

from funciones.P2.configuracion_red import obtener_adaptadores
from funciones.P3.modificar_dns import seleccionar_adaptador, dns_vel_test, obtener_ruta
from funciones.P4.generacion_xml import generar_xml


def recoger_datos_adaptador():
    """Recoge la configuración y las mediciones del adaptador elegido."""
    # seleccionamos un adaptador
    adaptador = seleccionar_adaptador()

    # retornamos si no se seleccionó ningún adaptador
    if not adaptador:
        return

    servidores_dns = adaptador["dns"]

    if not servidores_dns:
        print("No se encontraron servidores DNS para este adaptador.")
        return

    # Se conserva el orden de los servidores DNS tal como se obtuvieron del adaptador
    dns_primario = servidores_dns[0]

    # mostramos el adaptador seleccionado
    print(f"\nAdaptador seleccionado: {adaptador['nombre']}")

    # La función admite varios DNS, nosotros analizamos únicamente uno.
    tiempos = dns_vel_test([dns_primario])

    # Recuperamos la media del servidor analizado.
    media_dns = tiempos.get(dns_primario)

    if media_dns is None:
        print("No se pudo obtener el tiempo medio de respuesta del DNS.")
    else:
        print(f"Tiempo medio de respuesta: {media_dns:.2f} ms")

    # obtenemos la ruta hasta el servidor DNS
    ruta = obtener_ruta(dns_primario)

    if ruta is None:
        print("No se pudo obtener la ruta.")
    else:
        print("\n--- SALTOS REGISTRADOS ---")

        for salto in ruta["saltos"]:
            ip = salto["ip"]

            if ip is None:
                ip = "IP no disponible"

            print(f"Salto {salto['numero']}: {ip}")

        if ruta["destino_alcanzado"]:
            print(f"Saltos hasta el DNS: {ruta['numero_saltos']}")
        else:
            print("No se ha confirmado la llegada al DNS.")

    return {
        "adaptador": adaptador,
        "dns_primario": dns_primario,
        "media_dns_ms": media_dns,
        "ruta": ruta
    }


def submenu_red():
    """Gestiona la recogida de datos y su posterior exportación."""

    datos = None

    while True:
        print("\n--- INFORME DE RED ---")
        print("1. Obtener datos de un adaptador")
        print("2. Generar XML")
        print("0. Volver al menú principal")

        opcion = input("Selecciona una opción: ").strip()

        if opcion == "1":
            nuevos_datos = recoger_datos_adaptador()

            if nuevos_datos is not None:
                datos = nuevos_datos
                print("Datos recogidos correctamente.")

        elif opcion == "2":
            if datos is None:
                print("Primero debes obtener los datos de un adaptador.")
                continue

            nombre = input("Nombre del autor: ").strip()
            semestre = input("Semestre: ").strip()

            if not nombre or not semestre:
                print("Debes indicar el nombre y el semestre.")
                continue

            archivo = generar_xml(datos, nombre, semestre)

            if archivo is not None:
                print(f"XML generado y comprobado: {archivo}")

        elif opcion == "0":
            return

        else:
            print("Opción inválida.")