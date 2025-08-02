from flask import Flask, render_template_string, request, redirect
import sqlite3
from datetime import datetime, timedelta

app = Flask(__name__)
DB_NAME = "crm.db"

# Инициализация базы
def init_db():
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS leads (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product TEXT,
                link TEXT,
                client_price TEXT,
                our_price TEXT,
                status TEXT,
                comment TEXT,
                contact_date TEXT,
                closed INTEGER DEFAULT 0
            )
        """)

# Подсчёт дней с момента добавления
def days_since(date_str):
    try:
        d0 = datetime.strptime(date_str, '%Y-%m-%d').date()
        delta = (datetime.today().date() - d0).days
        return delta
    except:
        return 0

# Главная страница
@app.route("/")
def index():
    with sqlite3.connect(DB_NAME) as conn:
        leads = conn.execute("SELECT * FROM leads ORDER BY id DESC").fetchall()
    return render_template_string(TEMPLATE, leads=leads, days_since=days_since)

# Добавление
@app.route("/add", methods=["POST"])
def add():
    data = (
        request.form["product"],
        request.form["link"],
        request.form["client_price"],
        request.form["our_price"],
        request.form["status"],
        request.form["comment"],
        datetime.today().strftime('%Y-%m-%d')
    )
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute("""
            INSERT INTO leads (product, link, client_price, our_price, status, comment, contact_date)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, data)
    return redirect("/")

# Обновление
@app.route("/update/<int:lead_id>", methods=["POST"])
def update(lead_id):
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute("""
            UPDATE leads SET status=?, comment=? WHERE id=?
        """, (request.form["status"], request.form["comment"], lead_id))
    return redirect("/")

# Сброс даты
@app.route("/reset_date/<int:lead_id>", methods=["POST"])
def reset_date(lead_id):
    today = datetime.today().strftime('%Y-%m-%d')
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute("UPDATE leads SET contact_date=? WHERE id=?", (today, lead_id))
    return redirect("/")

# Закрытие (продано)
@app.route("/close/<int:lead_id>", methods=["POST"])
def close(lead_id):
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute("UPDATE leads SET closed=1 WHERE id=?", (lead_id,))
    return redirect("/")

# HTML-шаблон
TEMPLATE = """
<!doctype html>
<title>CRM</title>
<style>
    body { background: #1c1f26; color: #f0f0f0; font-family: sans-serif; padding: 2em; }
    input, select, textarea, button {
        padding: 4px; margin: 2px; width: 100%; border-radius: 4px;
    }
    input[type="text"], textarea { background: #2a2e38; color: #fff; border: 1px solid #444; }
    button { background: #445; color: #fff; border: none; cursor: pointer; }
    table { border-collapse: collapse; width: 100%; margin-top: 2em; }
    th, td { border: 1px solid #333; padding: 6px; text-align: left; }
    tr.green { background-color: #294834; }
    tr.yellow { background-color: #4d4d1a; }
    tr.red { background-color: #552222; }
    tr.closed { background-color: #444; color: #999; text-decoration: line-through; }
    .form-inline { display: flex; flex-direction: column; gap: 4px; }
</style>

<h1>Добавить позицию</h1>
<form action="/add" method="post" class="form-inline">
    <input name="product" placeholder="Название товара" required>
    <input name="link" placeholder="Ссылка на товар" required>
    <input name="client_price" placeholder="Цена клиента">
    <input name="our_price" placeholder="Наша цена">
    <input name="status" placeholder="Статус (новый / перезвонить)">
    <input name="comment" placeholder="Комментарий">
    <button type="submit">Добавить</button>
</form>

<h2>Заявки</h2>
<table>
    <tr>
        <th>ID</th><th>Товар</th><th>Ссылка</th><th>Цена клиента</th><th>Наша цена</th>
        <th>Статус</th><th>Комментарий</th><th>Дата</th><th>Действия</th>
    </tr>
    {% for l in leads %}
        {% set days = days_since(l[7]) %}
        {% if l[8] == 1 %}
            <tr class="closed">
        {% elif days == 0 %}
            <tr class="green">
        {% elif days == 1 %}
            <tr class="yellow">
        {% else %}
            <tr class="red">
        {% endif %}
            <td>{{l[0]}}</td>
            <td>{{l[1]}}</td>
            <td><a href="{{l[2]}}" target="_blank" style="color:#9cf;">Ссылка</a></td>
            <td>{{l[3]}}</td>
            <td>{{l[4]}}</td>
            <td>{{l[5]}}</td>
            <td>{{l[6]}}</td>
            <td>{{l[7]}}</td>
            <td>
                <form action="/update/{{l[0]}}" method="post" style="margin-bottom:4px;">
                    <input name="status" value="{{l[5]}}">
                    <input name="comment" value="{{l[6]}}">
                    <button>Сохранить</button>
                </form>
                <form action="/reset_date/{{l[0]}}" method="post" style="display:inline;">
                    <button>Сбросить дату</button>
                </form>
                <form action="/close/{{l[0]}}" method="post" style="display:inline;">
                    <button>Закрыть</button>
                </form>
            </td>
        </tr>
    {% endfor %}
</table>
"""

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000)
