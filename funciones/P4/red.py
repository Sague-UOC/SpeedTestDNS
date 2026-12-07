'''----------- OPCION MENU 7 -----------

'''

import subprocess
from ipaddress import IPv4Address, ip_address

from funciones.P2.configuracion_red import obtener_adaptadores
from funciones.P3.modificar_dns import seleccionar_adaptador, dns_vel_test


def submenu_red():
    """ submenú para la selección de adaptador """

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