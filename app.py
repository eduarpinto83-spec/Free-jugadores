from flask import Flask, render_template, request, redirect, url_for
import sqlite3

app = Flask(__name__)

def init_db():
    conn = sqlite3.connect('jugadores.db')
    c = conn.cursor()

    c.execute('''
        CREATE TABLE IF NOT EXISTS jugadores (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nick TEXT,
            id_free TEXT,
            clan TEXT,
            nombre TEXT,
            zona TEXT,
            categoria TEXT,
            telefono TEXT
        )
    ''')

    conn.commit()
    conn.close()

init_db()

@app.route('/')
def inicio():
    conn = sqlite3.connect('jugadores.db')
    c = conn.cursor()

    c.execute("SELECT * FROM jugadores")
    jugadores = c.fetchall()

    c.execute("SELECT zona, COUNT(*) FROM jugadores GROUP BY zona")
    conteo = c.fetchall()

    conn.close()

    return render_template('index.html', jugadores=jugadores, conteo=conteo)

@app.route('/registrar', methods=['POST'])
def registrar():
    nick = request.form['nick']
    id_free = request.form['id_free']
    clan = request.form['clan']
    nombre = request.form['nombre']
    zona = request.form['zona']
    categoria = request.form['categoria']
    telefono = request.form['telefono']

    conn = sqlite3.connect('jugadores.db')
    c = conn.cursor()
    c.execute("INSERT INTO jugadores (nick, id_free, clan, nombre, zona, categoria, telefono) VALUES (?, ?, ?, ?, ?, ?, ?)",
              (nick, id_free, clan, nombre, zona, categoria, telefono))
    conn.commit()
    conn.close()

    return redirect(url_for('inicio'))

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
