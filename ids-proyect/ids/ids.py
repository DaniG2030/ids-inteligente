import os
from scapy.all import sniff
import fdb
from datetime import datetime

DB_HOST = os.getenv("DB_HOST", "firebird")
DB_PATH = os.getenv("DB_PATH", "/var/lib/firebird/data/ids_db.fdb")
DB_USER = os.getenv("DB_USER", "SYSDBA")
DB_PASS = os.getenv("DB_PASS", "masterkey")

def conectar_db():
    return fdb.connect(
        dsn=f"{DB_HOST}/3050:{DB_PATH}",
        user=DB_USER,
        password=DB_PASS
    )

def guardar_log(ip, tipo, descripcion):
    try:
        con = conectar_db()
        cur = con.cursor()

        cur.execute(
            "INSERT INTO LOGS (IP, TIPO, DESCRIPCION, FECHA) VALUES (?, ?, ?, ?)",
            (ip, tipo, descripcion, datetime.now())
        )

        con.commit()
        con.close()
    except Exception as e:
        print("[ERROR IDS DB]:", e)

def analizar_paquete(pkt):
    try:
        if pkt.haslayer("IP"):
            ip = pkt["IP"].src

            if pkt.haslayer("TCP"):
                guardar_log(ip, "TCP", "Paquete TCP detectado")
            elif pkt.haslayer("UDP"):
                guardar_log(ip, "UDP", "Paquete UDP detectado")

    except Exception as e:
        print("[ERROR IDS]:", e)

sniff(prn=analizar_paquete, store=0)
