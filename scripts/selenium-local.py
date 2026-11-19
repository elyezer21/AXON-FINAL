"""Ejecuta la regresión de AXON con PostgreSQL y documentos temporales."""

import argparse
import csv
import os
from pathlib import Path
import re
import secrets
import shutil
import socket
import subprocess
import sys
import tempfile
import time
from urllib.error import URLError
from urllib.request import ProxyHandler, build_opener


ROOT = Path(__file__).resolve().parent.parent
TOMCAT_PORT = re.compile(r"Tomcat started on port (\d+) \(http\)")


def executable(name, directory=None):
    path = shutil.which(name, path=str(directory) if directory else None)
    if not path:
        raise RuntimeError(f"No se encontró {name}. Revisa el PATH o --pg-bin para PostgreSQL.")
    return str(Path(path).resolve())


def free_port():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def app_url(process, log):
    opener = build_opener(ProxyHandler({}))
    deadline = time.monotonic() + 90
    while process.poll() is None and time.monotonic() < deadline:
        match = TOMCAT_PORT.search(log.read_text(encoding="utf-8", errors="replace"))
        if match:
            url = f"http://127.0.0.1:{match[1]}"
            try:
                with opener.open(f"{url}/salud", timeout=2) as response:
                    if response.status == 200:
                        return url
            except (URLError, TimeoutError):
                pass
        time.sleep(0.5)
    raise RuntimeError("AXON no respondió en su puerto temporal. Revisa target/selenium-local-app.log.")


def stop_app(process):
    if process.poll() is None:
        process.terminate()
        try:
            process.wait(timeout=15)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()


def run_suite(maven, java, initdb, pg_ctl, visible, temp):
    if os.name == "nt":
        # initdb y pg_ctl reducen sus privilegios de administrador en Windows.
        identity = subprocess.check_output(["whoami", "/user", "/fo", "csv", "/nh"],
                                           text=True, errors="replace")
        _, sid = next(csv.reader(identity.splitlines()))
        subprocess.run(["icacls", str(temp), "/grant", f"*{sid}:(OI)(CI)F"],
                       check=True, stdout=subprocess.DEVNULL)

    data = temp / "postgres"
    pg_log = temp / "postgres.log"
    password_file = temp / "postgres-password"
    password = secrets.token_hex(24)
    password_file.write_text(password + "\n", encoding="ascii")
    try:
        subprocess.run([initdb, "-D", str(data), "-U", "axon_e2e", "--auth=scram-sha-256",
                        f"--pwfile={password_file}", "--no-locale", "--encoding=UTF8"],
                       check=True, stdout=subprocess.DEVNULL)
    finally:
        password_file.unlink()

    port = free_port()
    app_log = ROOT / "target" / "selenium-local-app.log"
    # Evita heredar ajustes de la demo, incluidos perfiles y URLs de Flyway.
    app_env = {key: value for key, value in os.environ.items()
               if not key.upper().startswith(("AXON_", "SPRING_", "SERVER_", "LOGGING_"))
               and key.upper() not in {"JAVA_TOOL_OPTIONS", "JDK_JAVA_OPTIONS", "_JAVA_OPTIONS"}}
    app_env["AXON_DB_PASSWORD"] = password
    jar = next((ROOT / "target").glob("axon-*.jar"))
    try:
        subprocess.run([pg_ctl, "-D", str(data), "-l", str(pg_log), "-o",
                        f"-h 127.0.0.1 -p {port} -c unix_socket_directories=", "-w", "start"], check=True)
        with app_log.open("w", encoding="utf-8") as output:
            app = subprocess.Popen([java, "-jar", str(jar), "--spring.profiles.active=dev",
                                    "--server.address=127.0.0.1", "--server.port=0",
                                    f"--spring.datasource.url=jdbc:postgresql://127.0.0.1:{port}/postgres",
                                    "--spring.datasource.username=axon_e2e",
                                    f"--axon.almacen.dir={temp / 'almacen'}"],
                                   cwd=temp, env=app_env, stdout=output, stderr=subprocess.STDOUT)
            try:
                url = app_url(app, app_log)
                subprocess.run([maven, "verify", "-Pe2e", f"-Daxon.e2e.url={url}",
                                f"-Daxon.e2e.headless={str(not visible).lower()}"], cwd=ROOT, check=True)
            finally:
                stop_app(app)
    finally:
        if (data / "postmaster.pid").exists():
            subprocess.run([pg_ctl, "-D", str(data), "-m", "fast", "-w", "stop"], check=True)
        if pg_log.exists():
            shutil.copyfile(pg_log, ROOT / "target" / "selenium-local-postgres.log")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pg-bin", type=Path, help="Carpeta bin de PostgreSQL 17")
    parser.add_argument("--visible", action="store_true", help="Abrir Chrome con ventana")
    args = parser.parse_args()

    maven = executable("mvn")
    java = executable("java")
    pg_bin = args.pg_bin
    if not pg_bin and not shutil.which("initdb") and shutil.which("pg_config"):
        pg_bin = Path(subprocess.check_output(["pg_config", "--bindir"], text=True).strip())
    initdb = executable("initdb", pg_bin)
    pg_ctl = executable("pg_ctl", pg_bin)
    subprocess.run([maven, "clean", "package", "-DskipTests"], cwd=ROOT, check=True)
    with tempfile.TemporaryDirectory(prefix="axon-selenium-") as directory:
        run_suite(maven, java, initdb, pg_ctl, args.visible, Path(directory).resolve())


if __name__ == "__main__":
    try:
        main()
    except (OSError, RuntimeError, subprocess.CalledProcessError) as error:
        print(f"Selenium local: {error}", file=sys.stderr)
        sys.exit(1)
