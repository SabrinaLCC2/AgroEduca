from flask import Flask, render_template, request, redirect, url_for, g, flash, session, send_from_directory
import sqlite3, os, requests
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from functools import wraps

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DB_PATH = os.path.join(BASE_DIR, 'agroeduca.db')
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'static', 'uploads')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
ALLOWED_EXTENSIONS = {'png','jpg','jpeg','gif','mp4','mp3','wav'}

app = Flask(__name__)
app.secret_key = os.environ.get('AGROEDUCA_SECRET','troque-esta-chave-por-uma-secreta')
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.',1)[1].lower() in ALLOWED_EXTENSIONS

def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(DB_PATH)
        db.row_factory = sqlite3.Row
    return db

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

def init_db():
    db = get_db()
    with app.open_resource('schema.sql') as f:
        db.executescript(f.read().decode('utf8'))
    db.commit()

def login_required(f):
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Faça login para acessar esta página.')
            return redirect(url_for('login', next=request.path))
        return f(*args, **kwargs)
    return decorated_function

@app.route('/init-db')
def initdb_route():
    init_db()
    return 'Banco inicializado. Remova ou proteja esta rota em produção.'

############### AUTH #################
@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        username = request.form['username'].strip()
        password = request.form['password']
        name = request.form.get('name','')
        if not username or not password:
            flash('Usuário e senha são obrigatórios.')
            return redirect(url_for('register'))
        db = get_db()
        existing = db.execute('SELECT id FROM users WHERE username = ?', (username,)).fetchone()
        if existing:
            flash('Nome de usuário já existe.')
            return redirect(url_for('register'))
        pwd_hash = generate_password_hash(password)
        db.execute('INSERT INTO users (username, password_hash, name) VALUES (?,?,?)', (username, pwd_hash, name))
        db.commit()
        flash('Registro realizado com sucesso. Faça login.')
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        username = request.form['username'].strip()
        password = request.form['password']
        db = get_db()
        user = db.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()
        if user and check_password_hash(user['password_hash'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            flash('Login efetuado com sucesso.')
            next_url = request.args.get('next') or url_for('dashboard')
            return redirect(next_url)
        flash('Credenciais inválidas.')
        return redirect(url_for('login'))
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Você saiu.')
    return redirect(url_for('index'))

############### PUBLIC PAGES #################
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/tutorials')
def tutorials():
    db = get_db()
    rows = db.execute('SELECT * FROM tutorials ORDER BY id DESC').fetchall()
    return render_template('tutorials.html', tutorials=rows)

############### USER / FARMER #################
@app.route('/dashboard')
@login_required
def dashboard():
    return render_template('dashboard.html')

@app.route('/farmer/register', methods=['GET','POST'])
@login_required
def farmer_register():
    db = get_db()
    if request.method == 'POST':
        name = request.form['name']
        location = request.form['location']
        soil = request.form['soil']
        climate = request.form['climate']
        crop = request.form['crop']
        size = request.form['size']
        user_id = session['user_id']
        db.execute('INSERT INTO farmers (user_id, name, location, soil, climate, crop, size) VALUES (?,?,?,?,?,?,?)',
                   (user_id, name, location, soil, climate, crop, size))
        db.commit()
        flash('Propriedade cadastrada.')
        return redirect(url_for('my_farms'))
    return render_template('farmer_register.html')

@app.route('/my-farms')
@login_required
def my_farms():
    db = get_db()
    farms = db.execute('SELECT * FROM farmers WHERE user_id = ?', (session['user_id'],)).fetchall()
    return render_template('my_farms.html', farms=farms)

@app.route('/profile/<int:farmer_id>')
@login_required
def profile(farmer_id):
    db = get_db()
    farmer = db.execute('SELECT * FROM farmers WHERE id = ? AND user_id = ?', (farmer_id, session['user_id'])).fetchone()
    if farmer is None:
        flash('Propriedade não encontrada.')
        return redirect(url_for('my_farms'))
    size_val = 1 if farmer['size']=='Pequena' else 10 if farmer['size']=='Média' else 50
    machines = db.execute('SELECT * FROM machines WHERE min_size <= ? ORDER BY min_size', (size_val,)).fetchall()
    seeds = db.execute('SELECT * FROM seeds WHERE climate = ? OR climate = "any"', (farmer['climate'],)).fetchall()
    return render_template('profile.html', farmer=farmer, machines=machines, seeds=seeds)

############### FEATURES #################
@app.route('/machines')
def machines():
    db = get_db()
    rows = db.execute('SELECT * FROM machines').fetchall()
    return render_template('machines.html', machines=rows)

@app.route('/seeds')
def seeds():
    db = get_db()
    rows = db.execute('SELECT * FROM seeds').fetchall()
    return render_template('seeds.html', seeds=rows)

@app.route('/irrigation', methods=['GET','POST'])
def irrigation():
    result = None
    if request.method == 'POST':
        try:
            area = float(request.form.get('area', 0))
            crop_water_need = float(request.form.get('crop_water_need', 5))
            liters_per_day = area * crop_water_need * 10000 * 0.001
            result = {'area': area, 'crop_water_need': crop_water_need, 'liters_per_day': round(liters_per_day,2)}
        except Exception as e:
            flash('Erro no cálculo. Verifique os valores.')
    return render_template('irrigation.html', result=result)

############### TUTORIALS / UPLOAD #################
@app.route('/tutorials/upload', methods=['GET','POST'])
@login_required
def upload_tutorial():
    db = get_db()
    if request.method == 'POST':
        title = request.form.get('title','').strip()
        description = request.form.get('description','').strip()
        file = request.files.get('file')
        filename = None
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            save_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            # avoid overwrite
            base, ext = os.path.splitext(filename)
            counter = 1
            while os.path.exists(save_path):
                filename = f"{base}_{counter}{ext}"
                save_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                counter += 1
            file.save(save_path)
        db.execute('INSERT INTO tutorials (title, description, filename) VALUES (?,?,?)', (title, description, filename))
        db.commit()
        flash('Tutorial enviado com sucesso.')
        return redirect(url_for('tutorials'))
    return render_template('upload_tutorial.html')

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

############### WEATHER INTEGRATION #################
def get_weather_openweathermap(location):
    # Chave da API definida diretamente
    api_key = "324bba4ff76b1115402ee781f5ee8ea2"
    try:
        url = f"https://api.openweathermap.org/data/2.5/weather?q={location}&appid={api_key}&lang=pt_br&units=metric"
        resp = requests.get(url, timeout=5)
        if resp.status_code != 200:
            return {'error': f'Erro da API: {resp.status_code}'}
        data = resp.json()
        desc = data['weather'][0]['description']
        temp = data['main']['temp']
        return {'location': location, 'description': desc, 'temperature': temp}
    except Exception as e:
        return {'error': str(e)}


@app.route('/weather/<location>')
def weather(location):
    # try OpenWeatherMap first
    data = get_weather_openweathermap(location)
    # if error, fall back to placeholder
    if data.get('error'):
        data = {'location': location, 'forecast_next_days': [{'day':'Hoje','desc':'Dados de clima não disponíveis. Configure OPENWEATHER_API_KEY.'}]}
        return render_template('weather.html', data=data)
    # adapt to template shape
    forecast = [{'day':'Agora', 'desc': f"{data.get('description')} - {data.get('temperature')} °C"}]
    render_data = {'location': location, 'forecast_next_days': forecast}
    return render_template('weather.html', data=render_data)
@app.route('/weather', methods=['POST'])
def weather_form():
    city = request.form.get('city', '').strip()
    if not city:
        flash('Digite uma cidade.')
        return redirect(url_for('index'))
    return redirect(url_for('weather', location=city))


if __name__ == '__main__':
    if not os.path.exists(DB_PATH):
        with app.app_context():
            init_db()
    app.run(debug=True, host='0.0.0.0')
