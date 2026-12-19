#!/usr/bin/env python3
"""Вимірювання для практичної роботи 6: що видно в потоці та яка затримка (paho-mqtt).

  wire  - пропустити одне MQTT-повідомлення через локальний ретранслятор, який записує байти
          клієнт -> брокер (аналог перехоплення в мережі), і показати, що видно в потоці
  bench - виміряти час підключення та круговий час публікації QoS 1

Приклади:
  python measure.py wire  --port 1883
  python measure.py wire  --port 1883 --user sensor01 --password-env MQTT_PASS
  python measure.py wire  --host localhost --port 8883 --cafile certs/ca.crt --user sensor01 --password-env MQTT_PASS
  python measure.py bench --host localhost --port 8883 --cafile certs/ca.crt --user sensor01 --password-env MQTT_PASS

Пароль береться зі змінної оточення; у виводі він маскується символами ***.
"""
import argparse
import os
import socket
import statistics
import threading
import time

import paho.mqtt.client as mqtt

BASE = "college/alk43/greenhouse"
PAYLOAD = '{"temp": 24.5}'


def make_client(args, client_id):
    try:
        c = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=client_id)
    except AttributeError:
        c = mqtt.Client(client_id=client_id)
    if args.user:
        c.username_pw_set(args.user, os.environ.get(args.password_env, ""))
    if args.cafile:
        c.tls_set(ca_certs=args.cafile)
    return c


def relay(listen_port, host, port, store):
    srv = socket.socket()
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind(("127.0.0.1", listen_port))
    srv.listen(5)

    def pump(src, dst, rec):
        try:
            while True:
                data = src.recv(4096)
                if not data:
                    break
                if rec is not None:
                    rec.append(data)
                dst.sendall(data)
        except OSError:
            pass
        try:
            dst.shutdown(socket.SHUT_WR)
        except OSError:
            pass

    def run():
        try:
            while True:
                a, _ = srv.accept()
                b = socket.create_connection((host, port))
                threading.Thread(target=pump, args=(a, b, store), daemon=True).start()
                threading.Thread(target=pump, args=(b, a, None), daemon=True).start()
        except OSError:
            pass

    threading.Thread(target=run, daemon=True).start()
    return srv


def printable(data):
    return "".join(chr(x) if 32 <= x < 127 else "." for x in data)


def cmd_wire(args):
    password = os.environ.get(args.password_env, "") if args.user else ""
    store = []
    srv = relay(args.relay_port, args.host, args.port, store)
    c = make_client(args, "wiretest")
    c.connect("127.0.0.1", args.relay_port)
    c.loop_start()
    time.sleep(1)
    c.publish(f"{BASE}/telemetry", PAYLOAD, qos=1).wait_for_publish(5)
    time.sleep(0.5)
    c.loop_stop()
    c.disconnect()
    srv.close()
    raw = b"".join(store)
    shown = raw[:args.dump]
    text = printable(shown)
    hexs = shown.hex(" ")
    if password:
        text = text.replace(password, "***")
    print(f"Перехоплено клієнт -> брокер: {len(raw)} байт (порт {args.port})")
    print("ASCII:", text)
    print("HEX:  ", hexs[:3 * 28].strip(), "...")
    print("У потоці видно: тема=%s, значення температури=%s, пароль=%s" % (
        BASE.encode() in raw, PAYLOAD.encode() in raw, bool(password) and password.encode() in raw))
    return 0


def cmd_bench(args):
    conn = []
    for i in range(args.n):
        c = make_client(args, f"bench-c{i}")
        done = []
        c.on_connect = lambda cl, u, f, r, p=None: done.append(time.perf_counter())
        t = time.perf_counter()
        c.connect(args.host, args.port)
        c.loop_start()
        while not done and time.perf_counter() - t < 5:
            time.sleep(0)  # активне очікування: таймер Windows має крок близько 15 мс
        conn.append(((done[0] if done else time.perf_counter()) - t) * 1000)
        c.loop_stop()
        c.disconnect()
    c = make_client(args, "bench-pub")
    c.connect(args.host, args.port)
    c.loop_start()
    time.sleep(0.5)
    rtt = []
    t0 = time.perf_counter()
    for _ in range(args.msgs):
        t = time.perf_counter()
        c.publish(f"{BASE}/telemetry", PAYLOAD, qos=1).wait_for_publish(5)
        rtt.append((time.perf_counter() - t) * 1000)
    total = time.perf_counter() - t0
    c.loop_stop()
    c.disconnect()

    def p95(v):
        return sorted(v)[int(len(v) * 0.95) - 1]

    print(f"Підключення ({args.n} разів): середнє {statistics.mean(conn):.2f} мс, медіана {statistics.median(conn):.2f} мс, p95 {p95(conn):.2f} мс")
    print(f"Публікація QoS 1 ({args.msgs} повідомлень): середнє {statistics.mean(rtt):.3f} мс, медіана {statistics.median(rtt):.3f} мс, p95 {p95(rtt):.3f} мс, {args.msgs / total:.0f} повідомл./с")
    return 0


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("command", choices=["wire", "bench"])
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--port", type=int, default=1883)
    p.add_argument("--user")
    p.add_argument("--password-env", default="MQTT_PASS")
    p.add_argument("--cafile")
    p.add_argument("--relay-port", type=int, default=12883)
    p.add_argument("--dump", type=int, default=160, help="скільки байт показати")
    p.add_argument("-n", type=int, default=30, help="кількість підключень для bench")
    p.add_argument("--msgs", type=int, default=200, help="кількість публікацій для bench")
    args = p.parse_args()
    raise SystemExit({"wire": cmd_wire, "bench": cmd_bench}[args.command](args))


if __name__ == "__main__":
    main()
