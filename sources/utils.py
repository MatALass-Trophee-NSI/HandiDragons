import base64
import os
import random
import string
from datetime import datetime, timedelta
import pymysql
from babel.dates import format_date
from flask import session, render_template
from flask_mail import Message
import platform

db_config = {
    "host": os.environ.get("MYSQL_HOST"),
    "user": os.environ.get("MYSQL_USER"),
    "password": os.environ.get("MYSQL_PASSWORD"),
    "database": os.environ.get("MYSQL_DB"),
}

"""
Séction Utilisateur
"""


def generatePassword():
    """Génère un mot de passe de 16 caractères avec au moins une majuscule, une minuscule, un chiffre et un caractère spécial."""
    while True:
        password = "".join(
            random.choice(
                string.ascii_lowercase
                + string.ascii_uppercase
                + string.digits
                + string.punctuation
            )
            for _ in range(16)
        )
        if (
            any(c.islower() for c in password)
            and any(c.isupper() for c in password)
            and any(c.isdigit() for c in password)
            and any(c in string.punctuation for c in password)
        ):
            return password


def emailExist(email):
    """
    Vérifie si un email existe déjà dans la base de données.
    """
    with pymysql.connect(**db_config) as conn:
        with conn.cursor() as cur:
            query = "SELECT COUNT(*) FROM utilisateurs WHERE email = %s"
            cur.execute(query, (email,))
            return cur.fetchone()[0] > 0


def getProfileData(table, profileId):
    """
    Récupère et transforme les données d'un profil
    """
    conn = getDbConnection()
    with conn.cursor(pymysql.cursors.DictCursor) as cursor:
        cursor.execute(f"SELECT * FROM {table} WHERE id = %s", (profileId,))
        profile = cursor.fetchone()

        conn.close()

        if profile:
            birthdate_obj = profile["birthday"]
            today = datetime.today().date()
            age = (
                today.year
                - birthdate_obj.year
                - ((today.month, today.day) < (birthdate_obj.month, birthdate_obj.day))
            )
            profile["age"] = age

            profile["formatted_birthday"] = format_date(
                birthdate_obj, format="d MMMM yyyy", locale="fr_FR"
            )

            if profile.get("image"):
                profile["image_base64"] = base64.b64encode(profile["image"]).decode(
                    "utf-8"
                )

        return profile


"""
Séction Message
"""


def getMessage(messageType, tableName, lang):
    connection = getDbConnection()

    if lang == "fr":
        with connection.cursor() as cursor:
            cursor.execute(
                f"SELECT frenchMessage FROM {tableName} WHERE messageType = %s",
                (messageType,),
            )
            result = cursor.fetchone()
        cursor.close()
        connection.close()
        return result[0] if result else "Message inconnu"
    elif lang == "en":
        with connection.cursor() as cursor:
            cursor.execute(
                f"SELECT englishMessage FROM {tableName} WHERE messageType = %s",
                (messageType,),
            )
            result = cursor.fetchone()
        cursor.close()
        connection.close()
        return result[0] if result else "Message not found"


def updateMessage(messageType, tableName, frenchMessage=None, englishMessage=None):
    connection = getDbConnection()
    with connection.cursor() as cursor:
        if frenchMessage is not None and englishMessage is not None:
            cursor.execute(
                f"UPDATE {tableName} SET frenchMessage = %s, englishMessage = %s WHERE messageType = %s",
                (frenchMessage, englishMessage, messageType),
            )
        elif frenchMessage is not None:
            cursor.execute(
                f"UPDATE {tableName} SET frenchMessage = %s WHERE messageType = %s",
                (frenchMessage, messageType),
            )
        elif englishMessage is not None:
            cursor.execute(
                f" UPDATE {tableName}  SET englishMessage = %s WHERE messageType = %s",
                (englishMessage, messageType),
            )
        connection.commit()
    connection.close()


def getAllMessages(table_name):
    connection = getDbConnection()
    with connection.cursor() as cursor:
        cursor.execute(
            f"SELECT messageType, frenchMessage, englishMessage FROM {table_name}"
        )
        result = cursor.fetchall()
    connection.close()
    return result


def getTables():
    connection = getDbConnection()
    with connection.cursor() as cursor:
        cursor.execute(
            """
            SHOW TABLES LIKE '%message%'
        """
        )
        result = cursor.fetchall()
    connection.close()
    return [table[0] for table in result]


def addMessage(messageType, tableName, frenchMessage, englishMessage):
    connection = getDbConnection()
    with connection.cursor() as cursor:
        cursor.execute(
            f"INSERT INTO {tableName} (messageType, frenchMessage, englishMessage) VALUES (%s, %s, %s)",
            (messageType, frenchMessage, englishMessage),
        )
    connection.commit()
    connection.close()


def deleteMessage(messageType, tableName):
    connection = getDbConnection()
    with connection.cursor() as cursor:
        cursor.execute(
            f"SELECT COUNT(*) FROM {tableName} WHERE messageType = %s", (messageType,)
        )
        result = cursor.fetchone()

        if result[0] == 0:
            connection.close()
            return "Aucun message trouvé avec ce type."

        cursor.execute(
            f"DELETE FROM {tableName} WHERE messageType = %s", (messageType,)
        )
        connection.commit()
    connection.close()
    return "Message supprimé avec succès."


"""
Séction général
"""


def sendEmail(recipient, subject: str, content: str, filePath: str = None):
    from main import mail, app

    if (
        session.get("role", 0) == 0
        or session.get("role", 0) == 3
        or session.get("role", 0) == 4
    ):
        return render_template(
            "users/login.html",
            error_message=getMessage(
                "accessDenied", "globalmessages", session.get("language", "fr")
            ),
        )

    try:
        msg = Message(subject, recipients=[recipient])
        msg.body = content

        if filePath and os.path.exists(filePath):
            with app.open_resource(filePath) as fichier:
                msg.attach(
                    os.path.basename(filePath),
                    "application/octet-stream",
                    fichier.read(),
                )

        mail.send(msg)

        return getMessage("emailSent", "globalmessages", session.get("language", "fr"))
    except Exception as e:

        return getMessage(
            "emailError", "globalmessages", session.get("language", "fr").format(str(e))
        )


def matchesReminder():
    from main import app

    with app.app_context():
        date_match = (datetime.now() + timedelta(days=2)).date()

        conn = getDbConnection()
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM matchs WHERE date = %s", (date_match,))
            matchs = cursor.fetchall()

            cursor.execute("SELECT email FROM utilisateurs WHERE results = 1")
            recipients = cursor.fetchall()

            cursor.close()
            conn.close()

        if matchs:
            sujet = "Rappel de match"
            contenu = f"Un match est prévu dans deux jours :\n\n"

            for match in matchs:
                contenu += f"- {match[3]} vs {match[4]} à {match[1]} le {match[2]}\n"

            users = [r[0] for r in recipients]
            sendEmail(users, sujet, contenu, None)


def getDbConnection():
    if platform.system() == "Windows":
        return pymysql.connect(**db_config)
    else:
        return pymysql.connect(
            unix_socket=os.environ.get("UNIX_SOCKET"),
            user=os.environ.get("VPS_DB_USER"),
            password=os.environ.get("VPS_DB_PASSWORD"),
            database=os.environ.get("VPS_DB"),
        )
