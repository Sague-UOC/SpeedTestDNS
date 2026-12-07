'''----------- OPCION MENU 6 -----------

'''

import subprocess
from ipaddress import IPv4Address
from pathlib import Path
from datetime import datetime

import funciones.P2.configuracion_red as configuracion_red # Podemos aprovechar las funciones de configuracion_red.py
import funciones.P3.archivos as archivos # Podemos aprovechar las funciones de archivos.py

from time import perf_counter
import dns.exception
import dns.resolver

def seleccionar_adaptador():
    """Selecciona un adaptador de red."""

    # Obtenemos la lista de adaptadores de red
    adaptadores = configuracion_red.obtener_adaptadores()

    if not adaptadores:
        print("No se encontraron adaptadores de red.")
        return None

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
            continue

        if seleccion == 0:
            return None  # Volvemos al menú principal
        
        if 1 <= seleccion <= len(adaptadores):
            return adaptadores[seleccion - 1]

        print("Selección inválida. Intente nuevamente.")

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
    """Devuelve un diccionario {servidor: tiempo_medio_ms}.
    Para cada servidor exige cinco mediciones válidas, descarta
    la mayor y promedia las cuatro restantes.
    """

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

def obtener_ruta(servidor):
    """Devuelve el detalle de la ruta, o None si falla la ejecución. """

    try:
        servidor = str(IPv4Address(servidor))

        resultado = subprocess.run(
            ["tracert", "-4", "-d", "-h", "30", "-w", "500", servidor],
            capture_output=True,
            text=True,
            encoding="oem",
            errors="replace",
            timeout=60,
            check=True
        )

    except ValueError:
        print(f"{servidor}: dirección IPv4 no válida.")
        return None

    except subprocess.TimeoutExpired:
        print(f"{servidor}: tracert superó el tiempo máximo.")
        return None

    except (subprocess.CalledProcessError, OSError) as error:
        print(f"{servidor}: no se pudo completar tracert ({error}).")
        return None

    for linea in resultado.stdout.splitlines():
            saltos = []
    numero_saltos = None

    for linea in resultado.stdout.splitlines():
        campos = linea.split()

        # Solo procesamos las filas numeradas de la traza.
        if len(campos) < 2 or not campos[0].isdigit():
            continue

        numero = int(campos[0])
        ip_salto = None

        # Buscamos una IPv4 entre los datos de esta fila.
        # Si solo aparecen asteriscos, conservamos None.
        for campo in reversed(campos[1:]):
            try:
                ip_salto = str(IPv4Address(campo))

            except ValueError:
                continue

            else:
                break

        saltos.append({
            "numero": numero,
            "ip": ip_salto
        })

        # Conservamos el criterio anterior para reconocer el destino.
        if campos[-1] == servidor:
            numero_saltos = numero
            break

    return {
        "saltos": saltos,
        "numero_saltos": numero_saltos,
        "destino_alcanzado": numero_saltos is not None
    }

def obtener_saltos(servidor):
    """Devuelve los saltos hasta el destino, o None si no se determina.
    Lo vamos a utilizar para desempatar en caso de que haya varios servidores DNS con la misma media de tiempo."""

    ruta = obtener_ruta(servidor)

    if ruta is None:
        return None

    if ruta["numero_saltos"] is None:
        print(f"{servidor}: no se pudo determinar el número de saltos.")
    

    return ruta["numero_saltos"]

def desempatar_por_saltos(candidatos):
    """Devuelve el ganador y sus saltos | (None, None) si no se resuelve."""

    saltos_servidores = {}

    for servidor in candidatos:
        print(f"\nConsultando saltos hasta {servidor}...")
        saltos = obtener_saltos(servidor)

        if saltos is None:
            # Sin conocer todas las rutas no aseguramos cuál tiene menos saltos.
            return None, None

        saltos_servidores[servidor] = saltos
        print(f"{servidor}: {saltos} saltos.")

    if not saltos_servidores:
        return None, None

    ganador = min(saltos_servidores, key=saltos_servidores.get)

    return ganador, saltos_servidores[ganador]

def obtener_nombre_interfaz(adaptador):
    """Extrae el nombre de interfaz del encabezado de ipconfig.
    Hasta ahora guardamos el encabezado completo, pero para modificar 
    la configuración de DNS necesitamos solo el nombre de interfaz."""

    encabezado = adaptador["nombre"]

    prefijos = (
        "Adaptador de Ethernet ",
        "Adaptador de LAN inalámbrica ",
        "Adaptador desconocido ",
    )

    for prefijo in prefijos:
        if encabezado.startswith(prefijo):
            return encabezado[len(prefijo):]

    raise ValueError(f"No se reconoce el encabezado: {encabezado}") # Si no reconocemos el encabezado, lanzamos un error para que el usuario sepa que no se puede modificar la configuración de DNS de ese adaptador.


def modificar_dns(adaptador, servidor):
    """Guarda los DNS anteriores, aplica el ganador y verifica el resultado."""

    try:
        nombre = obtener_nombre_interfaz(adaptador)
        servidor = str(IPv4Address(servidor))

        # Consultamos también si los DNS anteriores eran DHCP o estáticos.
        anterior = subprocess.run(
            [
                "netsh", "interface", "ipv4", "show", "dnsservers",
                f"name={nombre}"
            ],
            capture_output=True,
            text=True,
            encoding="oem",
            errors="replace",
            timeout=10,
            check=True
        )

        carpeta = Path(__file__).resolve().parent.parent.parent
        fecha = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        ruta = carpeta / f"dns_anteriores_{fecha}.txt"

        # Conservamos una copia antes de ejecutar el cambio.
        ruta.write_text(
            f"Interfaz: {nombre}\n\n{anterior.stdout}",
            encoding="utf-8"
        )

        print(f"Configuración anterior guardada en: {ruta}")

        subprocess.run(
            [
                "netsh", "interface", "ipv4", "set", "dnsservers",
                f"name={nombre}",
                "source=static",
                f"address={servidor}",
                "validate=yes"
            ],
            capture_output=True,
            text=True,
            encoding="oem",
            errors="replace",
            timeout=30,
            check=True
        )

    except ValueError as error:
        print(f"No se puede realizar el cambio: {error}")
        return False

    except subprocess.CalledProcessError as error:
        detalle = (error.stdout or "") + (error.stderr or "")
        print(f"El comando terminó con un error:\n{detalle}")
        return False

    except subprocess.TimeoutExpired:
        print("El comando superó el tiempo máximo. Revisa la configuración actual.")
        return False

    except OSError as error:
        print(f"No se pudo completar la operación: {error}")
        return False

    # Volvemos a consultar para confirmar el cambio.
    adaptadores = configuracion_red.obtener_adaptadores()

    for actual in adaptadores:
        if actual["nombre"] == adaptador["nombre"]:
            if actual["dns"] == [servidor]:
                print(f"DNS IPv4 modificado y verificado: {servidor}")
                return True
            break

    print("El comando terminó, pero no se pudo verificar el cambio.")
    print("Comprueba el adaptador con ipconfig /all.")
    return False


def menu_modificar_dns():
    """Compara los DNS y aplica el ganador cuando corresponde."""

    dns_archivo = archivos.solicitar_archivo_dns()

    if not dns_archivo:
        return

    adaptador = seleccionar_adaptador()

    if adaptador is None:
        return

    dns_actuales = adaptador["dns"]

    print("\n--- DNS IPv4 ACTUALES ---")
    for dns in dns_actuales:
        print(dns)

    if not dns_actuales:
        print("No se encontraron DNS IPv4 configurados.")
        print("Se cancela: no podemos comparar con la configuración actual.")
        return

    # Validamos y normalizamos las direcciones antes de compararlas.
    try:
        dns_actuales = [str(IPv4Address(ip)) for ip in dns_actuales]
        dns_archivo = [str(IPv4Address(ip)) for ip in dns_archivo]

    except ValueError as error:
        print(f"Hay una dirección IPv4 no válida: {error}")
        return

    servidores = combinar_servidores_dns(dns_actuales, dns_archivo)
    tiempos = dns_vel_test(servidores)

    # Si falla un DNS actual, no afirmamos que el candidato lo supera.
    if any(dns not in tiempos for dns in dns_actuales):
        print("No se pudieron comparar todos los DNS actuales.")
        print("No se modifica la configuración.")
        return

    candidatos = obtener_dns_mas_rapidos(tiempos)

    if not candidatos:
        print("No hay resultados válidos. No se modifica la configuración.")
        return

    if len(candidatos) == 1:
        ganador = candidatos[0]
        saltos = obtener_saltos(ganador)

    else:
        print("\nEmpate en tiempo: comparamos los saltos.")
        ganador, saltos = desempatar_por_saltos(candidatos)

        if ganador is None:
            print("No se pudo resolver el empate. No se modifica el DNS.")
            return

    print(f"\nDNS ganador: {ganador}")
    print(f"Media: {tiempos[ganador]:.2f} ms")
    print(f"Saltos: {saltos if saltos is not None else 'no determinados'}")

    if ganador in dns_actuales:
        print("El ganador ya está configurado. No se modifica el DNS.")
        return

    if ganador not in dns_archivo:
        print("El ganador no pertenece al archivo. No se modifica el DNS.")
        return

    modificar_dns(adaptador, ganador)