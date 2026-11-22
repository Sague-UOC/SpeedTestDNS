'''----------- OPCION MENU 5 -----------

'''
import subprocess
from pathlib import Path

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

def informe_configuracion(configuracion):
    """Guarda en el archivo configuracionlocal_Sague.txt la configuración de red completa."""

    carpeta_proyecto = Path(__file__).resolve().parent.parent.parent
    ruta_txt = carpeta_proyecto / "configuracionlocal_Sague.txt"

    try:
        with ruta_txt.open(
            "w", # utilizamos esta config que crea el archivo si no existe, y lo reemlaza su contenidosi ya existe
            encoding= "utf-8"
        ) as archivo:
    
            # escribimos el informe en el archivo .txt creado
            archivo.write(configuracion)
    
    except OSError as error:
        print(f"No se ha podido guardar el informe: {error}")
    
    else:
        print(f"Informe guardado en: {ruta_txt}")

def menu_configuracion_red_completa():
    """Muestra la configuración de red completa al usuario."""

    print("\n--- CONFIGURACIÓN DE RED COMPLETA ---")
    configuracion = obtener_configuracion_completa()

    if configuracion:
        print(configuracion)
        informe_configuracion(configuracion)  # Guardamos el informe en un archivo
    else:
        print("No se pudo obtener la configuración de red completa.")