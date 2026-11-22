'''----------- OPCION MENU 6 -----------

'''

import subprocess

import funciones.P2.configuracion_red as configuracion_red # Podemos aprovechar las funciones de configuracion_red.py

from time import perf_counter
import dns.exception
import dns.resolver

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

def combinar_servidores_dns(dns_actuales, dns_archivo):
    """Combina los servidores DNS actuales con los del archivo, evitando duplicados."""

    servidores = []

    for ip in dns_actuales + dns_archivo:
        if ip not in servidores:
            servidores.append(ip)

    return servidores

def medir_consulta_dns(servidor, dominio="www.google.com"):
    """Devuelve la duración de una resolución DNS en ms(None si falla)."""

    # Consultamos el servidor recibido.
    resolver = dns.resolver.Resolver(configure=False)
    resolver.nameservers = [servidor]
    resolver.cache = None

    try:
        inicio = perf_counter()

        resolver.resolve(
            dominio,
            "A",          # Solicitamos direcciones IPv4.
            lifetime=2,   # Tiempo máximo de la resolución, en segundos.
            search=False
        )

        return (perf_counter() - inicio) * 1000 # Convertimos a milisegundos

    except (dns.exception.DNSException, OSError) as error:
        print(f"{servidor}: consulta fallida ({error})")
        return None

def dns_vel_test(servidores):
    """Realiza un test de velocidad a los servidores DNS y devuelve el más rápido.
    Tenemos en cuenta el método para la elección: cada uno se mide 5 veces, se descarta el peor
    tiempo y se calcula la media de los 4 restantes. El servidor con menor tiempo medio es el más rápido."""

    tiempos = {}

    for servidor in servidores:
        tiempos_servidor = []

        for intento in range(1, 6):
            tiempo = medir_consulta_dns(servidor)

            if tiempo is not None:
                tiempos_servidor.append(tiempo)
                print(f"{servidor} — intento {intento}: {tiempo:.2f} ms")

        if len(tiempos_servidor) != 5:
            print(f"{servidor}: no se pudieron realizar los 5 intentos, se descartan los resultados.")
            continue
        
        # Descartamos el peor tiempo y calculamos la media de los 4 restantes
        tiempos_servidor.remove(max(tiempos_servidor))
        media_tiempo = sum(tiempos_servidor) / len(tiempos_servidor)
        tiempos[servidor] = media_tiempo

    return tiempos # Devolvemos el diccionario completo para poder luego medir los empates por saltos


def obtener_dns_mas_rapidos(tiempos):
    """Devuelve los servidores empatados en la menor media.
    Si solo hay uno, ese es el más rápido con lo que no hace falta hacer el desempate."""

    if not tiempos:
        return []

    menor_media = min(tiempos.values())

    candidatos = []

    for servidor, media in tiempos.items(): # Utilizo el for ya que si lo hicieramos solo con el min() nos devolvería solo el primero que encuentre y no todos los empatados
        if media == menor_media:
            candidatos.append(servidor)

    return candidatos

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