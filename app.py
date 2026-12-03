import sys
sys.path.insert(0,'db/')
from dbhelper import getAll,getRecord,deleteRecord,addRecord,updateRecord
from bcrypt import gensalt,checkpw,hashpw
# import re
from flask import Flask, Response, render_template,redirect,session,request,flash,url_for


upload_folder:str = "static/img"
app:Flask = Flask(__name__)
app.config["UPLOAD_FOLDER"] = upload_folder
app.secret_key = 'c6dff56e-9d95-403b-83a8-5fe2ba619b7f'

salt = gensalt()

@app.after_request
def app_header(response):
    response.headers["Cache-Control"] = "no-cache,must-revalidate,no-store"
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"
    return response

@app.route('/main')
def main():
    if 'email' not in session:
        return redirect(url_for('index'))
    students:list = getAll('students')
    return render_template('main.html',students=students)
    

@app.route('/')
def index():
    if 'email' in session:
        return redirect(url_for('main'))
    else:
        return render_template('index.html')

@app.route("/login",methods=['POST'])
def login():

    if 'email' in session:
        return redirect(url_for('main'))
    
    email = request.form['email']
    password = request.form['password']
    
    user = getRecord('users', email=email,password=password)
    print(user)
    if len(user) > 0:
        session['email'] = email
        flash(f'Logged In! Welcome {(user[0][1]).upper()}','success')
        return redirect(url_for('main'))
    else: 
        flash("Wrong Email or Password","danger")
        return redirect(url_for('index'))
    
@app.route("/logout")
def logout():
    session.pop('email',None)
    session.clear()
    flash('Logged Out','success')
    return redirect(url_for('index'))
    
@app.route('/delete')
def delete():

    idno = request.args.get('idno')
    ok = deleteRecord('students',idno=idno)
    if ok:
        flash(f"Student {idno} deleted successfully", 'success')
    else:
        flash(f"Student {idno} not deleted", 'danger')
    return redirect(url_for('main'))
    
@app.route('/add',methods=['POST','GET'])
def add():
    file:any = request.files['webcam']
    idno = request.args.get('idno')
    firstname = request.args.get('firstname')
    lastname = request.args.get('lastname')
    course = request.args.get('course')
    level = request.args.get('level')
    filename:str = f"{upload_folder}/{idno}.png"
    file.save(filename)
    
    ok = addRecord('students',idno=idno,firstname=firstname,lastname=lastname,course=course,level=level,img=filename)
    return redirect(url_for('main'))

@app.route("/addstudent")
def addstudent():
    if 'email' not in session:
        return redirect('index')
    
    return render_template("add.html")

@app.route("/checker")
def checker():
    if 'email' not in session:
        return redirect('index')
    
    return render_template("checker.html")

@app.route('/checkstudent')
def checkstudent():
    idno = request.args.get('idno')
    students:list = getRecord('students',idno=idno)
    print(students)
    return render_template('checker.html',students=students)


@app.route('/update', methods=['POST'])
def update():
    
    idno = request.form.get('idno')
    firstname = request.form.get('firstname')
    lastname = request.form.get('lastname')
    course = request.form.get('course')
    level = request.form.get('level')
    
    ok = updateRecord('students',idno=idno,firstname=firstname,lastname=lastname,course=course,level=level)
    if ok:
        flash(f"Student [{idno}] successfully updated", 'success')
    else:
        flash(f'Student [{idno}] cannot be updated','danger')
    return redirect(url_for('main'))


@app.route('/signup')
def signup():
    return render_template('signup.html')

@app.route("/register",methods=['POST'])
def register():
    username = request.form['username']
    email = request.form['email']
    password = request.form['password']
    confirmpassword = request.form['confirmfield']

    if password != confirmpassword:
        flash('Passwords do not match', 'warning')
        return redirect(url_for('signup'))   
       
    ok = addRecord('users',email=email,password=password,username=username)
    if ok:
        flash('User Created successfully', 'success')
        return redirect(url_for('index'))
    else:
        flash('Email already used','danger')
        return redirect(url_for('signup'))
    

if __name__=="__main__":
    app.run(debug=True)