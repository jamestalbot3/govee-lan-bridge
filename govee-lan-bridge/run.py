"""Home Assistant App entrypoint for govee-lan-bridge.

Loads /data/options.json, auto-discovers Mosquitto credentials via the Supervisor
MQTT service API when mqtt_host is not explicitly configured, and execs bridge.py.
Standard library only.
"""

import json
import os
import socket
import sys
import time
import urllib.request

OPTIONS_PATH = "/data/options.json"
SUPERVISOR_MQTT_URL = "http://supervisor/services/mqtt"


def log(msg):
    print(time.strftime("%Y-%m-%d %H:%M:%S"), f"[ha-app] {msg}", flush=True)


def load_options():
    try:
        with open(OPTIONS_PATH, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {}
    except Exception as e:
        log(f"failed to read {OPTIONS_PATH}: {e!r}")
        return {}


def fetch_supervisor_mqtt():
    token = os.environ.get("SUPERVISOR_TOKEN")
    if not token:
        return {}
    req = urllib.request.Request(
        SUPERVISOR_MQTT_URL,
        headers={"Authorization": f"Bearer {token}"},
    )
    for attempt in range(1, 4):
        try:
            with urllib.request.urlopen(req, timeout=10) as resp:
                if resp.status == 200:
                    return (json.load(resp).get("data") or {})
        except Exception as e:
            log(f"supervisor MQTT lookup attempt {attempt}/3 failed: {e!r}")
            if attempt < 3:
                time.sleep(2)
    return {}


def host_resolvable(host, port):
    try:
        socket.getaddrinfo(host, int(port))
        return True
    except OSError:
        return False


def main():
    opts = load_options()

    mqtt_host = (opts.get("mqtt_host") or "").strip()
    mqtt_port = opts.get("mqtt_port")
    mqtt_user = (opts.get("mqtt_username") or "").strip()
    mqtt_pass = opts.get("mqtt_password") or ""

    if not mqtt_host:
        sup = fetch_supervisor_mqtt()
        if sup:
            sup_host = (sup.get("host") or "").strip()
            sup_port = sup.get("port") or 1883
            if sup_host and not host_resolvable(sup_host, sup_port):
                log(f"MQTT host '{sup_host}' not resolvable under host_network; falling back to 127.0.0.1")
                sup_host = "127.0.0.1"
            mqtt_host = sup_host or "127.0.0.1"
            mqtt_port = mqtt_port or sup_port
            if not mqtt_user and sup.get("username"):
                mqtt_user = sup["username"]
            if not mqtt_pass and sup.get("password"):
                mqtt_pass = sup["password"]
            log(f"resolved MQTT broker via Supervisor: {mqtt_host}:{mqtt_port}")
        else:
            mqtt_host = "127.0.0.1"
            mqtt_port = mqtt_port or 1883

    env = os.environ.copy()
    env.setdefault("CONFIG_PATH", "/data/govee_lan/devices.toml")
    env["MQTT_HOST"] = mqtt_host
    env["MQTT_PORT"] = str(mqtt_port or 1883)
    if mqtt_user:
        env["MQTT_USER"] = mqtt_user
    if mqtt_pass:
        env["MQTT_PASS"] = mqtt_pass

    if opts.get("govee2mqtt_url"):
        env["GOVEE2MQTT_URL"] = str(opts["govee2mqtt_url"])
    if opts.get("discovery_prefix"):
        env["DISCOVERY_PREFIX"] = str(opts["discovery_prefix"])
    if opts.get("discovery_interval") is not None:
        env["DISCOVERY_INTERVAL"] = str(opts["discovery_interval"])
    if opts.get("batch_window") is not None:
        env["BATCH_WINDOW"] = str(opts["batch_window"])
    if opts.get("max_frames_per_packet") is not None:
        env["MAX_FRAMES_PER_PACKET"] = str(opts["max_frames_per_packet"])

    os.execve(sys.executable, [sys.executable, "-u", "/app/bridge.py"], env)


if __name__ == "__main__":
    main()
