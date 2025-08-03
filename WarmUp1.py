from flask import Flask, render_template, session, redirect, url_for, flash, request
from flask_wtf import FlaskForm
from flask_sqlalchemy import SQLAlchemy
from wtforms import StringField, SubmitField
from wtforms.validators import DataRequired
import os

basedir = os.path.abspath(os.path.dirname(__file__))

app = Flask(__name__)
app.config['SECRET_KEY'] = '111!!!22@@precip33'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'data.sqlite')
app.config['SQLALCHEMY_COMMIT_ON_TEARDOWN'] = True

db = SQLAlchemy(app)
def createDB():
    #db.drop_all()
    db.create_all()
    print('Database Created.....')



class Role(db.Model):
    __tablename__ = 'roles'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(64), unique=True)
    users = db.relationship('User', backref='role')

    def __repr__(self):
        return '%r' % self.name

class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, index=True)
    role_id = db.Column(db.Integer, db.ForeignKey('roles.id'))

    def __repr__(self):
        return '%r' % self.username

class NameForm(FlaskForm):
   name = StringField('What is your name?', validators=[DataRequired()])
   submit = SubmitField('Submit')

class useRform(FlaskForm):
   name = StringField('name of user?', validators=[DataRequired()])
   role = StringField('role of user?', validators=[DataRequired()])
   submit = SubmitField('Submit')

@app.route('/', methods=['GET', 'POST'])
def index():
    name = None
    form = NameForm()
    if request.method == 'POST':
        if form.validate_on_submit():
            old_name = session['name']
            if old_name is not None and old_name != form.name.data:
                flash('Looks like you have changed your name!')

            session['name'] = form.name.data
            form.name.data = ''
            return redirect(url_for('index'))
        

    return render_template(
        'pages/index.html',
        form=form,
        name=session['name']
    )

@app.route('/usersFromDB', methods=['GET', 'POST'])
def usersFromDB():
    # name = None
    # role = None
    form = useRform()
    users = None
    try:
        usr = User.query.all()
        users = usr
        
    except Exception as e:
        print(e)
    finally:
        print(users)

    if request.method == 'POST':
        if form.validate_on_submit():
            new_user_role = Role.query.filter_by(name=form.role.data).first()
            new_user = User(username=form.name.data, role=new_user_role)
            db.session.add(new_user)
            db.session.commit()

            if form.name.data and form.role.data:
                flash(f'You\'ve added {form.name.data},as {form.role.data}' )

            form.name.data = ''
            form.role.data = ''
            return redirect(url_for('usersFromDB'))

    return render_template(
        'pages/usersFromDB.html',
        form=form,
        users=users
    )

@app.route('/delUsersFromDB/<name>')
def delUsersFromDB(name):
    usr = User.query.filter_by(username=name).first()
    db.session.delete(usr)
    db.session.commit()
    flash(f"You've deleted {name}")
    return redirect(url_for('usersFromDB'))

@app.route('/upUsersFromDB/<name>/<role>', methods=['GET', 'POST'])
def upUsersFromDB(name, role):
    #name = None
    #role = None
    form = useRform()
    usr = User.query.filter_by(username=name).first()

    if request.method == "POST":
        new_role = Role.query.filter_by(name=form.role.data).first()
        usr.name = form.name.data
        usr.role = new_role
        db.session.add(usr)
        db.session.commit()
        flash(f"You've updated {name}")
        return redirect(url_for('usersFromDB'))

    return render_template(
        'pages/updateUser.html',
        form=form,
        name=name,
        role=role
    )

@app.route('/user/<name>')
def user(name):
    return render_template(
        'pages/user.html', 
        name=name
    )


with app.app_context():
    createDB()


if __name__ == '__main__':
    app.run(debug=True)
    #createDB()
    