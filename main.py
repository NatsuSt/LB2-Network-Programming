import datetime
from flask import Flask, request, Response, jsonify
import requests
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///my_database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

with app.app_context():
    db.create_all()

class Profile(db.Model):
    __tablename__ = 'profile'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(20), nullable=False, unique=True)
    age = db.Column(db.Integer, nullable=False)

    def __repr__(self):
        return f"User: {self.username} age: {self.age}"

    def dict(self):
        return {'id': self.id, 'username': self.username, 'age': self.age}

@app.route("/")
def hello_world():
    return "Hello World!"


@app.route("/currency2")
def currency2(
        today: bool = False,
        key: str = "USD",
):
    args = request.args
    today = args.get("today")
    key = args.get("key")
    print(today)
    print(key)
    return "USD - 41,5"

@app.route("/content")
def content():
    headers = request.headers
    content = headers.get("content-type")
    # Define sample data to be returned as XML
    data = {
        'name': 'John Doe',
        'email': 'johndoe@example.com',
        'age': 30
    }
    if content == "application/json":
        return jsonify(data)
    elif content == "application/xml":
        # Convert data to XML format
        xml_data = f"""
                <user>
                    <name>{data['name']}</name>
                    <email>{data['email']}</email>
                    <age>{data['age']}</age>
                </user>
                """

        # Create a response with the XML content type
        response = Response(xml_data, mimetype='application/xml')
        return response
    else:
        response = f"Name: {data['name']}\nEmail: {data['email']}\nAge: {data['age']}\n"
        return Response(response, mimetype='text/plain')

@app.route("/currency", methods=["GET"])
def currency(
        today: bool = False,
        yesterday: bool = False,
):
    end_date = datetime.datetime.now()
    start_date = datetime.timedelta(1)
    start_date = end_date - start_date
    start_date_str = start_date.strftime('%Y%m%d')
    end_date_str = end_date.strftime('%Y%m%d')
    args = request.args
    today = args.get("today")
    yesterday = args.get("yesterday")
    if today is not None:
        params = {
            'start': end_date_str,
            'end': end_date_str,
            'json': ''
        }
        res = requests.get("https://bank.gov.ua/NBU_Exchange/exchange_site", params=params)
        return jsonify(res.json())
    elif yesterday is not None:
        params = {
            'start': start_date_str,
            'end': start_date_str,
            'json': ''
        }
        res = requests.get("https://bank.gov.ua/NBU_Exchange/exchange_site", params=params)
        return jsonify(res.json())
    else:
        return jsonify({"error": "Unexpected parameter"}), 404


@app.route("/users", methods=["GET"])
def user():
    users = Profile.query.all()
    result = []
    for user in users:
        result.append(user.dict())
    return jsonify(result)

@app.route("/users", methods=["POST"])
def users():
    data = request.get_json()
    username = data.get("username")
    age = data.get("age")
    if username is None or username == '' or age is None or age == '':
        return jsonify({"error": "Missing username or age"}), 400
    try:
        p = Profile(username=username, age=age)
        db.session.add(p)
        db.session.commit()
        user = Profile.query.filter_by(username=username).first().dict()
        return jsonify(user), 201
    except Exception as e:
        print(e)
        return jsonify({"error": "Username must be unique"}), 500



app.run(port=8000, debug=True)
