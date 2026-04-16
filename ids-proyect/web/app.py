from flask import Flask, render_template, request, redirect, session
import fdb
import bcrypt

app = Flask(__name__)
app.secret_key = "ids_secret_key"

# CONFIG DB
DB_HOST = "firebird"
DB_PATH = "/var/lib/firebird/data/ids_db.fdb"
DB_USER = "SYSDBA"
DB_PASS = "masterkey"


def conectar_db():
    return fdb.connect(
        dsn=f"{DB_HOST}/3050:{DB_PATH}",
        user=DB_USER,
        password=DB_PASS
    )


# ---------------- LOGIN ----------------
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        try:
            con = conectar_db()
            cur = con.cursor()

            cur.execute("SELECT PASSWORD_HASH FROM USUARIOS WHERE USERNAME = ?", (username,))
            user = cur.fetchone()

            con.close()  # 🔥 cerrar conexión

            if user:
                stored_hash = user[0]

                # Asegurar tipo correcto
                if isinstance(stored_hash, str):
                    stored_hash = stored_hash.encode()

                if bcrypt.checkpw(password.encode(), stored_hash):
                    session["user"] = username
                    return redirect("/dashboard")

            return "Credenciales incorrectas"

        except Exception as e:
            return f"Error interno: {e}"

    return render_template("login.html")


# ---------------- DASHBOARD ----------------
@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect("/")

    try:
        con = conectar_db()
        cur = con.cursor()

        cur.execute("SELECT ID, IP, TIPO, DESCRIPCION, FECHA FROM EVENTOS ORDER BY ID DESC")
        eventos = cur.fetchall()

        con.close()  # 🔥 cerrar conexión

        # DEBUG (puedes ver en logs)
        print("EVENTOS:", eventos)

        total = len(eventos)
        ataques = len([e for e in eventos if e[2] != "Normal"])

        return render_template(
            "dashboard.html",
            eventos=eventos,
            total=total,
            ataques=ataques
        )

    except Exception as e:
        return f"Error interno: {e}"


# ---------------- LOGOUT ----------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


# ---------------- RUN ----------------
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
