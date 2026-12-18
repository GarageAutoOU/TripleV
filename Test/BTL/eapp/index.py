from flask import Flask, render_template, request, redirect
from eapp import app, dao, login
from flask_login import login_user, logout_user, current_user, login_required


@app.route('/')
@login_required
def index():
    return render_template('index.html')


@login.user_loader
def load_user(user_id):
    return dao.get_user_by_id(user_id)


@app.route('/login')
def login_view():
    return render_template('login.html')


@app.route('/login', methods= ['post'])
def login_process():
    username = request.form['username']
    password = request.form['password']
    u = dao.authentication(username=username, password=password)
    if u:
        login_user(user=u)
        return redirect('/')


if __name__ == "__main__":

    with app.app_context():
        app.run(debug=True)
