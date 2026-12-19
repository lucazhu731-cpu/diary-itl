# Import
from flask import Flask, render_template, request, redirect, session
# Collegare la libreria del database
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash


app = Flask(__name__)
# Impostare la chiave segreta per la sessione
app.secret_key = 'il_mio_super_segreto_1234'
# Connettere SQLite
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///diary.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
# Creare il DB
db = SQLAlchemy(app)


# Creare la tabella delle schede
class Card(db.Model):
    # id
    id = db.Column(db.Integer, primary_key=True)
    # Titolo
    title = db.Column(db.String(100), nullable=False)
    # Sottotitolo
    subtitle = db.Column(db.String(300), nullable=False)
    # Testo
    text = db.Column(db.Text, nullable=False)
    # La mail del proprietario della scheda
    user_email = db.Column(db.String(100), nullable=False)

    def __repr__(self):
        return f'<Card {self.id}>'


# Consegna #1. Creare la tabella User
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    email = db.Column(db.String(100), nullable=False, unique=True)
    password = db.Column(db.String(200), nullable=False)

    def __repr__(self):
        return f'<User {self.email}>'


# Creare le tabelle se non esistono
with app.app_context():
    db.create_all()


# Pagina di login
@app.route('/', methods=['GET', 'POST'])
def login():
    error = ''
    if request.method == 'POST':
        form_login = request.form['email']
        form_password = request.form['password']

        # Consegna #4. Implementare l'autorizzazione
        user = User.query.filter_by(email=form_login).first()
        if user and check_password_hash(user.password, form_password):
            session['user_email'] = user.email
            return redirect('/index')
        error = 'Email o password non corretti'
        return render_template('login.html', error=error)

    return render_template('login.html', error=error)


# Pagina di registrazione
@app.route('/reg', methods=['GET', 'POST'])
def reg():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        # Consegna #3. Implementare la registrazione dell'utente
        if User.query.filter_by(email=email).first():
            return render_template('registration.html', error='Questa email è già registrata')
        user = User(email=email, password=generate_password_hash(password))
        db.session.add(user)
        db.session.commit()
        return redirect('/')

    return render_template('registration.html')


# Pagina "Chi sono"
@app.route('/chi-sono')
def chi_sono():
    return render_template('about.html')


# Uscire dall'account
@app.route('/logout')
def logout():
    session.pop('user_email', None)
    return redirect('/')


# Pagina dei contenuti
@app.route('/index')
def index():
    # Consegna #4. Gli utenti vedono solo le proprie schede
    email = session.get('user_email')
    if not email:
        return redirect('/')
    cards = Card.query.filter_by(user_email=email).order_by(Card.id).all()
    return render_template('index.html', cards=cards)


# Pagina con la scheda
@app.route('/card/<int:id>')
def card(id):
    email = session.get('user_email')
    if not email:
        return redirect('/')
    card = Card.query.filter_by(id=id, user_email=email).first_or_404()
    return render_template('card.html', card=card)


# Pagina di creazione della voce
@app.route('/create')
def create():
    if not session.get('user_email'):
        return redirect('/')
    return render_template('create_card.html')


# Il modulo di creazione della scheda
@app.route('/form_create', methods=['GET', 'POST'])
def form_create():
    email = session.get('user_email')
    if not email:
        return redirect('/')
    if request.method == 'POST':
        title = request.form['title']
        subtitle = request.form['subtitle']
        text = request.form['text']

        # Consegna #4. La scheda viene creata per l'utente corretto
        card = Card(title=title, subtitle=subtitle, text=text, user_email=email)
        db.session.add(card)
        db.session.commit()
        return redirect('/index')
    return render_template('create_card.html')


if __name__ == "__main__":
    app.run(debug=True)
