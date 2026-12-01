from flask import Blueprint, render_template, request, redirect, url_for, session
from database import db, Resultado, User, Aluno

home_route = Blueprint('home', __name__)
RESPOSTAS = {"q1": "2", "q2": "berlin", "q3": "F"}

@home_route.route('/')
def home():
    return redirect(url_for('home.login'))

@home_route.route('/login', methods=['GET', 'POST'])
def login():
    erro = None
    if request.method == 'POST':
        user = User.query.filter_by(email=request.form['login'].strip()).first()
        if user and user.password_hash == request.form['password']:
            session['role'] = user.role
            if user.role == 'admin':
                return redirect(url_for('admin.alunos'))
            session['numero'] = Aluno.query.filter_by(user_id=user.id).first().numero
            return redirect(url_for('home.start'))
        erro = 'alguns dos dados estao errados, Tente novamente.'
    return render_template('login.html', erro=erro)

@home_route.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('home.login'))

@home_route.route('/start', methods=['GET', 'POST'])
def start():
    if session.get('role') != 'aluno':
        return redirect(url_for('home.login'))
    if request.method == 'POST':
        nota = sum(1 for q, certa in RESPOSTAS.items() if request.form.get(q) == certa)
        db.session.add(Resultado(numero=session['numero'], nota=nota, total=len(RESPOSTAS)))
        db.session.commit()
        return render_template('start.html', nota=nota, total=len(RESPOSTAS))
    return render_template('start.html')