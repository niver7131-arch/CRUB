from flask import Flask, request, render_template, url_for, redirect
import sqlite3

app = Flask(__name__)

def init_database():
    conn = sqlite3.connect("kardex.db")
    conn.execute("""
        CREATE TABLE IF NOT EXISTS personas(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            telefono TEXT NOT NULL,
            fecha_nac DATE NOT NULL
        )
    """)
    
    cursor = conn.execute("SELECT COUNT(*) FROM personas")
    count = cursor.fetchone()[0]
    
    if count == 0:
        personas_ejemplo = [
            ("Alan Brito", "77712345", "2000-05-15"),
            ("Ricardo Tapia", "77711111", "2000-02-28"),
            ("Zacarias Flores", "79245678", "2026-04-01")
        ]
        conn.executemany("INSERT INTO personas (nombre, telefono, fecha_nac) VALUES (?, ?, ?)", personas_ejemplo)
        conn.commit()
    
    conn.close()

init_database()    

@app.route("/")
def index():
    conn = sqlite3.connect("kardex.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.execute("SELECT * FROM personas ORDER BY id")
    personas = cursor.fetchall()
    conn.close()
    return render_template('index.html', personas=personas)

@app.route("/nuevo", methods=['GET', 'POST'])
def nuevo():
    if request.method == 'POST':
        nombre = request.form['nombre']
        telefono = request.form['telefono']
        fecha_nac = request.form['fecha_nac']
        
        conn = sqlite3.connect("kardex.db")
        conn.execute("INSERT INTO personas (nombre, telefono, fecha_nac) VALUES (?, ?, ?)",
                     (nombre, telefono, fecha_nac))
        conn.commit()
        conn.close()
        
        return redirect(url_for('index'))
    
    # HTML directo sin usar nuevo.html
    return '''
    <!DOCTYPE html>
    <html lang="es">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Nuevo Registro - Kardex</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    </head>
    <body>
        <div class="container mt-4">
            <h2>Nuevo Registro</h2>
            <form method="POST">
                <div class="mb-3">
                    <label for="nombre" class="form-label">Nombre:</label>
                    <input type="text" class="form-control" id="nombre" name="nombre" required>
                </div>
                
                <div class="mb-3">
                    <label for="telefono" class="form-label">Teléfono:</label>
                    <input type="text" class="form-control" id="telefono" name="telefono" required>
                </div>
                
                <div class="mb-3">
                    <label for="fecha_nac" class="form-label">Fecha de Nacimiento:</label>
                    <input type="date" class="form-control" id="fecha_nac" name="fecha_nac" required>
                </div>
                
                <button type="submit" class="btn btn-primary">Guardar</button>
                <a href="/" class="btn btn-secondary">Cancelar</a>
            </form>
        </div>
    </body>
    </html>
    '''

@app.route("/editar/<int:id>", methods=['GET', 'POST'])
def editar(id):
    conn = sqlite3.connect("kardex.db")
    conn.row_factory = sqlite3.Row
    
    if request.method == 'POST':
        nombre = request.form['nombre']
        telefono = request.form['telefono']
        fecha_nac = request.form['fecha_nac']
        
        conn.execute("UPDATE personas SET nombre=?, telefono=?, fecha_nac=? WHERE id=?", 
                     (nombre, telefono, fecha_nac, id))
        conn.commit()
        conn.close()
        
        return redirect(url_for('index'))
    
    cursor = conn.execute("SELECT * FROM personas WHERE id=?", (id,))
    persona = cursor.fetchone()
    conn.close()
    
    return f'''
    <!DOCTYPE html>
    <html lang="es">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Editar Persona - Kardex</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    </head>
    <body>
        <div class="container mt-4">
            <h2>Editar Persona</h2>
            <form method="POST">
                <div class="mb-3">
                    <label for="nombre" class="form-label">Nombre:</label>
                    <input type="text" class="form-control" id="nombre" name="nombre" value="{persona['nombre']}" required>
                </div>
                
                <div class="mb-3">
                    <label for="telefono" class="form-label">Teléfono:</label>
                    <input type="text" class="form-control" id="telefono" name="telefono" value="{persona['telefono']}" required>
                </div>
                
                <div class="mb-3">
                    <label for="fecha_nac" class="form-label">Fecha de Nacimiento:</label>
                    <input type="date" class="form-control" id="fecha_nac" name="fecha_nac" value="{persona['fecha_nac']}" required>
                </div>
                
                <button type="submit" class="btn btn-primary">Actualizar</button>
                <a href="/" class="btn btn-secondary">Cancelar</a>
            </form>
        </div>
    </body>
    </html>
    '''

@app.route("/eliminar/<int:id>")
def eliminar(id):
    conn = sqlite3.connect("kardex.db")
    conn.execute("DELETE FROM personas WHERE id=?", (id,))
    conn.commit()
    conn.close()
    
    return redirect(url_for('index'))

if __name__ == "__main__":
    app.run(debug=True)
