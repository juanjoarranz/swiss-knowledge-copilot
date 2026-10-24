import json
import subprocess
from dataclasses import asdict, is_dataclass

from rich.console import Console

console = Console()


def to_serializable(obj):
    """Converts an arbitrary object into a JSON-serializable type.

    Handles Pydantic objects (v1 and v2), @dataclass, and standard Python
    classes. As a last resort, converts the object to its text
    representation with str().

    Args:
        obj: Object to convert (Pydantic model, dataclass, instance, etc.).

    Returns:
        A serializable representation (dict, list, str, etc.) of the object.
    """
    # If it's Pydantic v2
    if hasattr(obj, "model_dump"):
        return obj.model_dump()
    # If it's Pydantic v1
    if hasattr(obj, "dict"):
        return obj.dict()
    # If it's a @dataclass
    if is_dataclass(obj):
        return asdict(obj)
    # If it's a standard Python class
    if hasattr(obj, "__dict__"):
        return obj.__dict__
    return str(obj)


def to_json(data):
    """Serializes `data` to a formatted JSON string.

    Uses `to_serializable` as the `default` function to support objects not
    directly serializable by the json module.

    Args:
        data: Object or structure to serialize.

    Returns:
        str: JSON string with 2-space indentation, preserving
        non-ASCII characters.
    """
    return json.dumps(data, default=to_serializable, indent=2, ensure_ascii=False)


def to_print(valid_json):
    """Prints a JSON string to the console with formatting and colors.

    Args:
        valid_json: Valid JSON string to print.
    """
    console.print_json(valid_json)


def to_copy(valid_json):
    """Copies a JSON string to the Windows clipboard using the `clip` command.

    Args:
        valid_json: Valid JSON string to copy.

    Raises:
        subprocess.CalledProcessError: If the `clip` command fails.
    """
    subprocess.run("clip", input=valid_json.encode("utf-16le"), check=True)


"""
# 1. Genera el JSON válido como cadena de texto
json_valido = json.dumps(data, default=to_serializable, indent=2, ensure_ascii=False)

# 2. Imprime en consola con formato y colores correctos
console.print_json(json_valido)

# 3. Opcional: Guárdalo directamente en un archivo .json para no tener que copiarlo a mano
with open("salida.json", "w", encoding="utf-8") as f:
    f.write(json_valido)

# 4. Enviarlo directamente al portapapeles de Windows
    subprocess.run("clip", input=valid_json.encode("utf-16le"), check=True)
"""
