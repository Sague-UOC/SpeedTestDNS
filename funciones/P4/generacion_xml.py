'''----------- OPCION SUBMENÚ 2 - GENERAR XML -----------

'''
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path


def agregar_elemento(padre, etiqueta, valor):
    """Añade un elemento con texto y representa los datos ausentes."""

    elemento = ET.SubElement(padre, etiqueta)
    elemento.text = "No disponible" if valor is None else str(valor)

    return elemento


def generar_xml(datos, nombre, semestre):
    """Genera y comprueba un informe XML.
    Recibe los datos recogidos, el nombre del autor y el semestre.
    Devuelve la ruta del archivo generado, o None si falla.
    """

    momento = datetime.now().astimezone()

    # Creamos el elemento raíz del documento.
    raiz = ET.Element("informe_red")

    # Información del autor y fecha real de generación.
    generado = ET.SubElement(raiz, "generado")
    autor = ET.SubElement(generado, "autor")

    agregar_elemento(autor, "nombre", nombre)
    agregar_elemento(autor, "semestre", semestre)
    agregar_elemento(
        autor,
        "fecha",
        momento.isoformat(timespec="seconds")
    )

    # Configuración del adaptador seleccionado.
    adaptador = datos["adaptador"]
    nodo_adaptador = ET.SubElement(raiz, "adaptador")

    for campo in ("nombre", "ip", "mascara", "puerta_enlace"):
        agregar_elemento(nodo_adaptador, campo, adaptador[campo])

    # DNS analizado y tiempo medio en milisegundos.
    nodo_dns = ET.SubElement(nodo_adaptador, "dns")

    agregar_elemento(nodo_dns, "primario", datos["dns_primario"])

    media = datos["media_dns_ms"]

    agregar_elemento(
        nodo_dns,
        "tiempo_medio_ms",
        None if media is None else f"{media:.2f}"
    )

    # Resultado de la traza y detalle de sus saltos.
    ruta = datos["ruta"]
    nodo_ruta = ET.SubElement(nodo_dns, "ruta")

    if ruta is None:
        estado = "No disponible"
        numero_saltos = None
        saltos = []
    else:
        estado = (
            "Destino alcanzado"
            if ruta["destino_alcanzado"]
            else "Destino no alcanzado"
        )
        numero_saltos = ruta["numero_saltos"]
        saltos = ruta["saltos"]

    agregar_elemento(nodo_ruta, "estado", estado)
    agregar_elemento(nodo_ruta, "numero_saltos", numero_saltos)

    nodo_saltos = ET.SubElement(nodo_ruta, "saltos")

    for salto in saltos:
        nodo_salto = ET.SubElement(nodo_saltos, "salto")

        agregar_elemento(nodo_salto, "numero", salto["numero"])
        agregar_elemento(nodo_salto, "ip", salto["ip"])

    # Preparamos el documento con una indentación legible.
    arbol = ET.ElementTree(raiz)
    ET.indent(arbol, space="    ")

    # Guardamos los informes en su propia carpeta.
    carpeta = Path(__file__).resolve().parent.parent.parent / "informes_red_xml"
    archivo = carpeta / (f"informe_red_{momento.strftime('%Y%m%d_%H%M%S_%f')}.xml")

    try:
        carpeta.mkdir(parents=True, exist_ok=True)

        arbol.write(
            archivo,
            encoding="utf-8",
            xml_declaration=True
        )

        # Volvemos a leer el fichero para comprobar su sintaxis XML.
        ET.parse(archivo)

    except (OSError, ET.ParseError) as error:
        print(f"No se pudo generar o comprobar el XML: {error}")
        return None

    return archivo