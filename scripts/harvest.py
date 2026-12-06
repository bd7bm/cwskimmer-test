#!/usr/bin/env python3
"""CW Skimmer telnet spot harvester (bounded): connect, login, log spots for N seconds, exit.
Usage: harvest.py <out.log> <seconds> [host] [port]
"""
import socket, sys, time

OUT = sys.argv[1]
SECONDS = float(sys.argv[2]) if len(sys.argv) > 2 else 60
HOST = sys.argv[3] if len(sys.argv) > 3 else "127.0.0.1"
PORT = int(sys.argv[4]) if len(sys.argv) > 4 else 7300
CALL = "BD7BM"

def main():
    f = open(OUT, "a", encoding="utf-8", buffering=1)
    def log(line):
        ts = time.strftime("%H:%M:%S")
        f.write(f"[{ts}] {line}\n")
        print(f"[{ts}] {line}", flush=True)
    deadline = time.time() + SECONDS
    while time.time() < deadline:
        try:
            s = socket.create_connection((HOST, PORT), timeout=5)
            s.settimeout(2)
            log("=== connected ===")
            buf = b""
            sent_call = False
            t0 = time.time()
            while time.time() < deadline:
                try:
                    data = s.recv(4096)
                except socket.timeout:
                    if not sent_call and time.time() - t0 > 3:
                        s.sendall((CALL + "\r\n").encode())
                        sent_call = True
                        log(f"=== sent callsign {CALL} ===")
                    continue
                if not data:
                    log("=== disconnected ===")
                    break
                buf += data
                while b"\n" in buf:
                    line, buf = buf.split(b"\n", 1)
                    txt = line.decode("utf-8", "ignore").rstrip("\r")
                    if txt.strip():
                        log(txt)
                    low = txt.lower()
                    if not sent_call and ("callsign" in low or "login" in low or "please enter" in low):
                        s.sendall((CALL + "\r\n").encode())
                        sent_call = True
                        log(f"=== sent callsign {CALL} ===")
            try:
                s.close()
            except Exception:
                pass
        except Exception as e:
            log(f"=== connect error: {e}; retry in 3s ===")
            time.sleep(3)
    log("=== harvest done ===")

if __name__ == "__main__":
    main()
