from flask import Flask, render_template, request, redirect, url_for, session
import psycopg2
import os

app = Flask(__name__)
app.secret_key = 'free_jugadores_2026'

DATABASE_URL = os.environ.get('DATABASE_URL')

def get_db():
    conn = psycopg2.connect(DATABASE_URL, sslmode='require')
    return conn

def init_db():
    conn = get_db()
    c = conn.cursor()

    c.execute('''
        CREATE TABLE IF NOT EXISTS jugadores (
            id SERIAL PRIMARY KEY,
            nick TEXT,
            id_free TEXT,
            clan TEXT,
            nombre TEXT,
            zona TEXT,
            categoria TEXT,
            telefono TEXT,
            estado TEXT DEFAULT 'pendiente'
        )
    ''')

    c.execute('''
        CREATE TABLE IF NOT EXISTS torneos (
            id SERIAL PRIMARY KEY,
            nombre_torneo TEXT,
            premio TEXT,
            fecha TEXT,
            modalidad TEXT,
            cantidad TEXT,
            organizador TEXT,
            telefono TEXT,
            estado TEXT DEFAULT 'pendiente'
        )
    ''')

    conn.commit()
    c.close()
    conn.close()

init_db()

@app.route('/')
def inicio():
    conn = get_db()
    c = conn.cursor()

    c.execute("SELECT * FROM jugadores WHERE estado='aprobado'")
    jugadores = c.fetchall()

    c.execute("SELECT zona, COUNT(*) FROM jugadores WHERE estado='aprobado' GROUP BY zona")
    conteo = c.fetchall()

    c.execute("SELECT * FROM torneos WHERE estado='aprobado'")
    torneos = c.fetchall()

    c.close()
    conn.close()

    mensaje = session.pop('mensaje', None)

    return render_template('index.html', jugadores=jugadores, conteo=conteo, torneos=torneos, mensaje=mensaje)

@app.route('/registrar', methods=['POST'])
def registrar():
    nick = request.form['nick']
    id_free = request.form['id_free']
    clan = request.form['clan']
    nombre = request.form['nombre']
    zona = request.form['zona']
    categoria = request.form['categoria']
    telefono = request.form['telefono']

    conn = get_db()
    c = conn.cursor()
    c.execute("INSERT INTO jugadores (nick, id_free, clan, nombre, zona, categoria, telefono, estado) VALUES (%s, %s, %s, %s, %s, %s, %s, 'pendiente')",
              (nick, id_free, clan, nombre, zona, categoria, telefono))
    conn.commit()
    c.close()
    conn.close()

    session['mensaje'] = '✅ ¡Enviado! Tu registro está pendiente de aprobación por el administrador.'
    return redirect(url_for('inicio'))

@app.route('/agregar_torneo', methods=['POST'])
def agregar_torneo():
    nombre_torneo = request.form['nombre_torneo']
    premio = request.form['premio']
    fecha = request.form['fecha']
    modalidad = request.form['modalidad']
    cantidad = request.form['cantidad']
    organizador = request.form['organizador']
    telefono = request.form['telefono']

    conn = get_db()
    c = conn.cursor()
    c.execute("INSERT INTO torneos (nombre_torneo, premio, fecha, modalidad, cantidad, organizador, telefono, estado) VALUES (%s, %s, %s, %s, %s, %s, %s, 'pendiente')",
              (nombre_torneo, premio, fecha, modalidad, cantidad, organizador, telefono))
    conn.commit()
    c.close()
    conn.close()

    session['mensaje'] = '✅ ¡Enviado! Tu torneo está pendiente de aprobación por el administrador.'
    return redirect(url_for('inicio'))

@app.route('/admin')
def admin():
    conn = get_db()
    c = conn.cursor()

    c.execute("SELECT * FROM jugadores WHERE estado='pendiente'")
    jugadores_pendientes = c.fetchall()

    c.execute("SELECT * FROM torneos WHERE estado='pendiente'")
    torneos_pendientes = c.fetchall()

    c.close()
    conn.close()

    return render_template('admin.html', jugadores=jugadores_pendientes, torneos=torneos_pendientes)

@app.route('/aprobar_jugador/<int:id>')
def aprobar_jugador(id):
    conn = get_db()
    c = conn.cursor()
    c.execute("UPDATE jugadores SET estado='aprobado' WHERE id=%s", (id,))
    conn.commit()
    c.close()
    conn.close()
    return redirect(url_for('admin'))

@app.route('/rechazar_jugador/<int:id>')
def rechazar_jugador(id):
    conn = get_db()
    c = conn.cursor()
    c.execute("UPDATE jugadores SET estado='rechazado' WHERE id=%s", (id,))
    conn.commit()
    c.close()
    conn.close()
    return redirect(url_for('admin'))

@app.route('/aprobar_torneo/<int:id>')
def aprobar_torneo(id):
    conn = get_db()
    c = conn.cursor()
    c.execute("UPDATE torneos SET estado='aprobado' WHERE id=%s", (id,))
    conn.commit()
    c.close()
    conn.close()
    return redirect(url_for('admin'))

@app.route('/rechazar_torneo/<int:id>')
def rechazar_torneo(id):
    conn = get_db()
    c = conn.cursor()
    c.execute("UPDATE torneos SET estado='rechazado' WHERE id=%s", (id,))
    conn.commit()
    c.close()
    conn.close()
    return redirect(url_for('admin'))

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 5000)))
