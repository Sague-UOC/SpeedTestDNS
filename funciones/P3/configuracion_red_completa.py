'''----------- OPCION MENU 5 -----------

'''
import subprocess

import funciones.P2.configuracion_red as configuracion_red # Podemos aprovechar las funciones de configuracion_red.py

def obtener_configuracion_completa():
    """Consulta la configuración de red completa y la devuelve como texto."""

    try:
        resultado = subprocess.run(
            ["ipconfig", "/all"], # "/all" para obtener la configuración completa
            capture_output=True,
            text=True,
            encoding="oem",
            errors="replace",
            timeout=10,
            check=True
        )

    except subprocess.TimeoutExpired:
        print("La consulta ha superado el tiempo máximo.")
        return None

    except subprocess.CalledProcessError:
        print("El comando ipconfig terminó con un error.")
        return None

    except OSError as error:
        print(f"No se ha podido ejecutar ipconfig: {error}")
        return None

    return resultado.stdout # Devolvemos el texto completo de la configuración de red

def menu_configuracion_red_completa():
    """Muestra la configuración de red completa al usuario."""

    print("\n--- CONFIGURACIÓN DE RED COMPLETA ---")
    configuracion = obtener_configuracion_completa()

    if configuracion:
        print(configuracion)
    else:
        print("No se pudo obtener la configuración de red completa.")