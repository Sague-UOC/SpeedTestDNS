'''----------- OPCION MENU 4 -----------

'''
import funciones.P2.comprobacion_ip as comprobacion_ip # Podemos aprovechar las funciones de comprobacion_ip.py


def solicitar_archivo_dns():
    """Solicita el archivo de DNS, muestra sus IP y devuelve la lista."""

    nombre = input("Ingrese el nombre del archivo (.txt): ").strip()
    if not nombre:
        nombre = "DNSips_2026_1.txt"
        
    ubicacion = input("Ingrese la ruta del archivo [directorio actual]: ").strip()
    if not ubicacion:
        ubicacion = "."

    ruta = comprobacion_ip.obtener_ruta(nombre, ubicacion)

    try:
        # El archivo se cierra automáticamente al terminar el bloque with.
        with ruta.open("r", encoding="utf-8-sig") as archivo:
            ip_list = comprobacion_ip.guarda_ip_lista(archivo)

    except (UnicodeError, OSError) as error:
        print(f"No se pudo leer el archivo: {error}")
        return None

    if not ip_list:
        print("El archivo no contiene direcciones IP.")
        return None

    # Mostramos las IP leídas del archivo
    print("\n--- CONTENIDO DEL ARCHIVO DNS ---")
    for ip in ip_list:
        print(ip)

    return ip_list