#!/usr/bin/env python3
"""Installe uv dans ~/.local/bin, sans droits d'administrateur ni pip.

L'image de Paperclip contient Python, mais ni pip ni venv. uv crée
l'environnement du projet et installe les versions fixées dans `uv.lock`.
"""
import hashlib
import io
import os
import platform
import subprocess
import sys
import urllib.request
import zipfile

VERSION = "0.14.0"
BASE = "https://files.pythonhosted.org/packages/"
# Archives officielles publiées sur PyPI, avec leur empreinte SHA-256.
WHEELS = {
    "x86_64": (
        "82/2e/71128f4d8235d7d82560f0c9ab305f26880a2122e4402f464dff7aae14f1/uv-0.14.0-py3-none-manylinux2014_x86_64.manylinux_2_17_x86_64.whl",
        "db600d1278ae358b79cad74f956e1e147a9d234303dbf67c2749bb9f0446bb66",
    ),
    "aarch64": (
        "c3/9c/539451da25a0501c0512317f41678d73a97601e29693ea0737a4b3967c24/uv-0.14.0-py3-none-manylinux2014_aarch64.manylinux_2_17_aarch64.musllinux_1_1_aarch64.whl",
        "8e0f49f43a6b8dffa1101e53543e751f8ef2b89e2554b820dfd556bc4a4ae3c3",
    ),
}
TARGET = os.path.expanduser("~/.local/bin/uv")


def installed():
    try:
        out = subprocess.run([TARGET, "--version"], capture_output=True, text=True)
    except OSError:
        return False
    return out.returncode == 0 and out.stdout.split()[1:2] == [VERSION]


def main():
    if not installed():
        machine = platform.machine()
        if sys.platform != "linux" or machine not in WHEELS:
            sys.exit(f"Système non prévu ({sys.platform}, {machine}) : installe uv {VERSION} depuis https://docs.astral.sh/uv/")
        path, expected = WHEELS[machine]
        with urllib.request.urlopen(BASE + path, timeout=120) as response:
            data = response.read()
        if hashlib.sha256(data).hexdigest() != expected:
            sys.exit("Empreinte inattendue : uv n'est pas installé. Signale-le dans la tâche.")
        with zipfile.ZipFile(io.BytesIO(data)) as wheel:
            binary = wheel.read(f"uv-{VERSION}.data/scripts/uv")
        os.makedirs(os.path.dirname(TARGET), exist_ok=True)
        temporary = f"{TARGET}.{os.getpid()}"
        with open(temporary, "wb") as file:
            file.write(binary)
        os.chmod(temporary, 0o755)
        os.replace(temporary, TARGET)
    print(f"uv {VERSION} : {TARGET}")


if __name__ == "__main__":
    main()
