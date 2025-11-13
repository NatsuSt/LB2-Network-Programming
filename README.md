# Лабораторна робота №2 Стешенко С.В. #

## Завдання 1 ##

В першому завданні виконано найпростійшу дію, запущено вебсервер за допомогою бібліотеки Flask
Для цього написано код:

```
from flask import Flask
app = Flask(__name__)

if __name__ == '__main__':
    app.run(port=8000, debug=True)
```

## Завдання 2 ##

Обробка простого GET-запиту з поверненням статичного значення, 
для цього було додано наступний фрагмент коду:

```
@app.route("/")
def hello_world():
    return "Hello World!"
```
Перевырити це можна простим переглядом сторынки в браузеры

![task2](img/task2.png)

## Завдання 3 ##

Написано просту обробку запиту метода GET сервером зі шляхом та 
параметрами в URL, схожим на "http://127.0.0.1:8000/currency?today&key=value"

```
@app.route("/currency")
def currency(
        today: bool = False,
        key: str = "USD",
):
    args = request.args
    today = args.get("today")
    key = args.get("key")
    print(today)
    print(key)
    return "USD - 41,5"
```

У результаті в терміналі буде інформація про вхідні параметри, а на виході статичне значення

![task3](img/task3.png)


## Завдання 4 ##

Отримання з заголовку параметру, та на основі цього, обирати тип повернення даних

```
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
```

У результаті, буде відповідь у заданому форматі

![task4](img/task4.png)


## Завдання 5 ##

Написано обробку запиту метода GET сервером зі шляхом та параметрами в URL: http://127.0.0.1:800/currency?(param), де допустимі значення param:
today - курс USD, актуальний на сьогодні
yesterday -  курс USD, актуальний на попередній день

```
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
```

У результаті отримано жаданий результат

![task5](img/task5.png)

Написано обробку методу POST веб-сервером. У тілі повідомлення передаються текстові дані. Ці дані зберігаються в базі даних
Для виконання завдання імпортовано додатковий модуль для Flask, SQLAlchemy яка допомагає виконувати зв'язок з БД. Для роботи створено клас та методи для його створення та перегляду даних
Додано код

```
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
```

В результаті все працює справно

![task6_1](img/task6_1.png)

Та отримати список користувачів можна за цією точкою і методом GET

![task6_2](img/task6_2.png)
