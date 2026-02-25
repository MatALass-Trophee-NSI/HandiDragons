from apscheduler.schedulers.background import BackgroundScheduler
from flask import Flask
from flask_mail import Mail
from flask_apscheduler import APScheduler
from datetime import datetime, timedelta
from dotenv import load_dotenv
from managers.routesManager import registerAllRoutes
from routes.home import base
from routes.teams import teams
from routes.users import users
from routes.application import application
from routes.news import news
from routes.messages import messages
from routes.matchs import matchs
from routes.gallery import gallery
from routes.admin import admin
from routes.subscription import subscription
from utils import matchesReminder
import locale
import os

load_dotenv()
"""
Les roles dans la db :
0 : utilisateur
1 : admin
2 : Owner
3 : Bénévole
4 : Partenaire
"""

app = Flask(__name__, template_folder="templates", static_folder="static")


app.config["SECRET_KEY"] = os.environ.get("FLASK_SECRET_KEY")


app.config["MYSQL_HOST"] = os.environ.get("MYSQL_HOST")
app.config["MYSQL_USER"] = os.environ.get("MYSQL_USER")
app.config["MYSQL_PASSWORD"] = os.environ.get("MYSQL_PASSWORD")
app.config["MYSQL_DB"] = os.environ.get("MYSQL_DB")

app.config["MAIL_SERVER"] = "smtp.gmail.com"
app.config["MAIL_PORT"] = 587
app.config["MAIL_USE_TLS"] = True
app.config["MAIL_DEFAULT_SENDER"] = os.environ.get("EMAIL")
app.config["MAIL_PASSWORD"] = os.environ.get("EMAIL_PASSWORD")
app.config["MAIL_USERNAME"] = os.environ.get("EMAIL_USERNAME")

mail = Mail(app)

locale.setlocale(locale.LC_TIME, "fr_FR.UTF-8")

registerAllRoutes()

app.register_blueprint(base)
app.register_blueprint(teams)
app.register_blueprint(users)
app.register_blueprint(application)
app.register_blueprint(news)
app.register_blueprint(messages)
app.register_blueprint(matchs)
app.register_blueprint(gallery)
app.register_blueprint(admin)
app.register_blueprint(subscription)


class Config:
    SCHEDULER_API_ENABLED = True


app.config.from_object(Config)
scheduler = APScheduler()

scheduler.add_job(
    id="RappelMatch",
    func=matchesReminder,
    trigger="interval",
    hours=24,
    next_run_time=datetime.now() + timedelta(seconds=10),
)

scheduler.init_app(app)
scheduler.start()

if __name__ == "__main__":
    app.run(host="0.0.0.0", debug=True, port=80)
