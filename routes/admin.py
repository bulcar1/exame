from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from database import db, User, Turma, Aluno, Resultado

admin_route = Blueprint("admin", __name__)

@admin_route.before_request
def so_admin():
    if session.get("role") != "admin":
        return redirect(url_for("home.login"))

@admin_route.route("/admin/alunos", methods=["GET", "POST"])
def alunos():
    if request.method == "POST":
        numero = request.form["numero"].strip()
        if Aluno.query.filter_by(numero=numero).first():
            flash("Número já existe")
        else:
            db.session.add(Aluno(
                numero=numero,
                nome=request.form["nome"].strip(),
                turma_id=request.form.get("turma_id") or None,
                user=User(email=numero, password_hash=request.form["password"], role="aluno"),
            ))
            db.session.commit()
        return redirect(url_for("admin.alunos"))

    resultados = {}
    for r in Resultado.query.order_by(Resultado.data).all():
        resultados.setdefault(r.numero, []).append(r)

    return render_template(
        "alunos.html",
        alunos=Aluno.query.order_by(Aluno.nome).all(),
        turmas=Turma.query.all(),
        resultados=resultados,
    )

@admin_route.route("/admin/alunos/<int:aluno_id>/password", methods=["POST"])
def alterar_password(aluno_id):
    Aluno.query.get_or_404(aluno_id).user.password_hash = request.form["password"]
    db.session.commit()
    return redirect(url_for("admin.alunos"))

@admin_route.route("/admin/alunos/<int:aluno_id>/apagar", methods=["POST"])
def apagar_aluno(aluno_id):
    aluno = Aluno.query.get_or_404(aluno_id)
    db.session.delete(aluno.user)
    db.session.delete(aluno)
    db.session.commit()
    return redirect(url_for("admin.alunos"))

@admin_route.route("/admin/turmas", methods=["POST"])
def criar_turma():
    nome = request.form["nome"].strip()
    if nome and not Turma.query.filter_by(nome=nome).first():
        db.session.add(Turma(nome=nome))
        db.session.commit()
    return redirect(url_for("admin.alunos"))