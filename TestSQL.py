import flask
from mysql.connector import connect, Error
import MySQLdb
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError
from flask import Flask
from flask import render_template, request,redirect, url_for
from urllib import parse

import mysql.connector
app = Flask(__name__)

def test_mysql_connector():
    try:
        connection = mysql.connector.connect(
            host='localhost',
            user='root',
            password='tigers',       
            database='datascience'
        )
        if connection.is_connected():
            print("MySQL Connector: Connection successful") 

    except Error as e:
        print(f"Error while connecting to MySQL: {e}")  

def error_redirect(error : Exception):
    message = parse.quote(f"Error type : {type(error)}, message : {str(error)}")
    return redirect(url_for("index") + f"?success=false&message={message}")

def success_redirect(message : str):
    message = parse.quote(message)
    return redirect(url_for("index") + f"?success=true&message={message}")

@app.route("/")
def index():
    try:
        connection = mysql.connector.connect(
            host='localhost',
            user='root',
            password='tigers',
            database='datascience'
        )
        cursor = connection.cursor(buffered=True)
        select_query = """
            select * from students
        """
        cursor.execute(select_query)
        results = cursor.fetchall()
        connection.commit()
        cursor.close()
        connection.close()
        
    except Error as e:
        print(f"Error getting students: {e}")
        return "An error occured loading students"


    return render_template("index.html", students=results, result=request.args.get("success"), message=request.args.get("message"))

@app.route("/submit", methods=["POST"])
def submit():
    first_name = request.form.get("first_name")
    last_name = request.form.get("last_name")
    email = request.form.get("email")
    grade_level = request.form.get("grade_level")
    enrollment_date = request.form.get("enrollment_date")
    try:
        connection = mysql.connector.connect(
            host='localhost',
            user='root',
            password='tigers',
            database='datascience'
        )
        cursor = connection.cursor()
        insert_query = """
            INSERT INTO students (first_name, last_name, email, grade_level, enrollment_date)
            VALUES (%s, %s, %s, %s, %s)
        """
        cursor.execute(insert_query, (first_name, last_name, email, grade_level, enrollment_date))
        connection.commit()
        cursor.close()
        connection.close()
        return success_redirect(f"Successfully inserted {first_name} {last_name} {email} {grade_level} {enrollment_date} into database")
    except Error as e:
        print(f"Error while inserting data into MySQL: {e}")
        return error_redirect(e)


@app.route("/update_student", methods=["POST"])
def update_student():
    updates = {
        "first_name": request.form.get("first_name"),
        "last_name": request.form.get("last_name"),
        "email": request.form.get("email"),
        "grade_level": request.form.get("grade_level"),
        "enrollment_date": request.form.get("enrollment_date")
    }
    try:
        connection = mysql.connector.connect(
            host='localhost',
            user='root',
            password='tigers',
            database='datascience'
        )

        updates_list = [f"{key} = %s" for key, value in updates.items() if value]

        values = [value[1] for value in updates.items() if value[1] != ""]
        student_id = request.form.get("student_id")
        if not student_id:
            return "Student ID is required for updating."
        values.append(student_id)

        
        cursor = connection.cursor()
        update_query = f"""
            UPDATE students
            SET {", ".join(updates_list)}
            WHERE student_id = %s
        """
        cursor.execute(update_query, values)
        connection.commit()
        cursor.close()
        connection.close()
        return success_redirect(f"Successfully updated student {student_id} with updates {values}")
    except Error as e:
        print(f"Error while updating data into MySQL: {e}")
        return error_redirect(e)
    
@app.route("/delete_student", methods=["POST"])
def delete_student():
    student_id = request.form.get("student_id")
    try:
        connection = mysql.connector.connect(
            host='localhost',
            user='root',
            password='tigers',
            database='datascience'
        )
        cursor = connection.cursor()
        delete_query = """
            DELETE FROM students WHERE student_id = %s
        """
        cursor.execute(delete_query, (student_id,))
        if cursor.fetchall() == []:
            raise ValueError(f"Student id {student_id} does not exist")
        connection.commit()
        cursor.close()
        connection.close()
        return success_redirect(f"Successful deletion of student : {student_id}")
    except (Error, ValueError) as e:
        print(f"Error while deleting student from MySQL: {e}")
        return error_redirect(e)

def main():
    test_mysql_connector()
    app.run()


if __name__ == "__main__":    
    main()