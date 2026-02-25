from flask import session, render_template, request, redirect, url_for, Blueprint
from werkzeug.security import generate_password_hash, check_password_hash
from utils import emailExist, getDbConnection, getMessage, generatePassword, sendEmail

users = Blueprint("users", __name__)


def becomeDragonPage():
    """
    Page pour devenir dragon
    """
    return render_template("users/becomeDragon.html", page_title="DEVENEZ UN DRAGON")


def register():
    """
    Permet à un utilisateur de s'inscrire en donnant son nom, prénom, adresse mail et mot de passe, peut aussi
    s'inscrire à la newsletter et aux résultats hebdomadaires des matchs.
    """
    if "email" in session:
        return render_template(
            "users/register.html",
            error_message=getMessage(
                "alreadyConnected", "usermessages", session.get("language", "fr")
            ),
            is_logged=True,
        )

    if request.method == "POST":

        name = request.form.get("name")
        familyName = request.form.get("familyName")
        email = request.form.get("email")
        password = request.form.get("password")
        newsletter = 1 if request.form.get("newsletter") else 0
        results = 1 if request.form.get("resultats") else 0
        language = request.form["language"]

        if name == "" or familyName == "" or email == "" or password == "":
            return render_template(
                "users/register.html",
                error_message=getMessage(
                    "errorNoField", "globalmessages", session.get("language", "fr")
                ),
            )

        if len(password) < 12:
            return render_template(
                "users/register.html",
                error_message=getMessage(
                    "errorPasswordLength", "usermessages", session.get("language", "fr")
                ),
            )

        hasDigit = False
        hasUpper = False
        hasSpecial = False

        for char in password:
            if char.isdigit():
                hasDigit = True
            elif char.isupper():
                hasUpper = True
            elif not char.isalnum():
                hasSpecial = True

        if not (hasDigit and hasUpper and hasSpecial):
            return render_template(
                "users/register.html",
                error_message=getMessage(
                    "errorPasswordContent",
                    "usermessages",
                    session.get("language", "fr"),
                ),
            )

        if "@" not in email or "." not in email or email.index("@") > email.index("."):
            return render_template(
                "users/register.html",
                error_message=getMessage(
                    "errorEmail", "usermessages", session.get("language", "fr")
                ),
            )

        if emailExist(email):
            return render_template(
                "users/register.html",
                error_message=getMessage(
                    "errorEmailExist", "usermessages", session.get("language", "fr")
                ).format(email),
            )

        conn = getDbConnection()
        with conn.cursor() as cursor:
            cursor.execute(
                "INSERT INTO utilisateurs (name, familyName, email, password, newsletter, results, role, languages) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
                (
                    name,
                    familyName,
                    email,
                    generate_password_hash(password),
                    newsletter,
                    results,
                    0,
                    language,
                ),
            )
            conn.commit()
            cursor.close()
            conn.close()

            return render_template(
                "users/login.html",
                success_message=getMessage(
                    "successRegister", "usermessages", session.get("language", "fr")
                ),
            )
    elif request.method == "GET":
        return render_template(
            "users/register.html",
        )


def connection():
    """
    Permet à un utilisateur de se connecter en donnant son adresse mail et son mot de passe
    """
    if "email" in session:
        return render_template(
            "users/login.html",
            error_message=getMessage(
                "alreadyConnected", "globalmessages", session.get("language", "fr")
            ),
            is_logged=True,
        )

    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        if not email or not password:
            return render_template(
                "users/login.html",
                error_message=getMessage(
                    "errorNoField", "globalmessages", session.get("language", "fr")
                ),
            )

        conn = getDbConnection()
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT name, familyName, email, password, newsletter, results, role, languages FROM utilisateurs WHERE email = %s",
                email,
            )
            user = cursor.fetchone()

            cursor.close()
            conn.close()

        if user and check_password_hash(user[3], password):
            session["name"] = user[0]

            session["familyName"] = user[1]
            session["email"] = user[2]
            session["newsletter"] = user[4]
            session["results"] = user[5]
            session["role"] = user[6]
            session["language"] = user[7]

            return redirect(url_for("users.becomeDragonPage"))
        else:
            return render_template(
                "users/login.html",
                error_message=getMessage(
                    "errorAccountNotExist",
                    "usermessages",
                    session.get("language", "fr"),
                ),
            )

    elif request.method == "GET":
        return render_template("users/login.html")


def profilePage():
    """
    Permet à un utilisateur de voir ses informations personnelles
    """
    if "email" in session:
        return render_template(
            "users/profile.html",
            prenom=session.get("name"),
            nom=session.get("familyName"),
            email=session.get("email"),
        )
    else:
        return redirect(url_for("users.connection"))


def profileEdit():
    """
    Permet à un utilisateur de modifier ses informations personnelles
    """
    if "email" in session:
        email = session.get("email")
        conn = getDbConnection()
        with conn.cursor() as cursor:
            cursor.execute("SELECT password FROM utilisateurs WHERE email = %s", email)
            password = cursor.fetchone()

            cursor.close()

        if request.method == "POST":

            newName = request.form["name"]
            newFamilyName = request.form["familyName"]
            newEmail = request.form["email"]
            newPassword = (
                request.form["password"] if request.form["password"] else password
            )

            if request.form["password"]:
                if len(newPassword) < 12:
                    return render_template(
                        "users/profileEdit.html",
                        error_message=getMessage(
                            "errorPasswordLength",
                            "usermessages",
                            session.get("language", "fr"),
                        ),
                    )
                hasDigit = any(char.isdigit() for char in newPassword)
                hasUpper = any(char.isupper() for char in newPassword)
                hasSpecial = any(not char.isalnum() for char in newPassword)

                if not (hasDigit and hasUpper and hasSpecial):
                    return render_template(
                        "users/profileEdit.html",
                        error_message=getMessage(
                            "errorPasswordContent",
                            "usermessages",
                            session.get("language", "fr"),
                        ),
                    )

            if (
                "@" not in newEmail
                or "." not in newEmail
                or newEmail.index("@") > newEmail.index(".")
            ):
                return render_template(
                    "users/profileEdit.html",
                    error_message=getMessage(
                        "errorEmail", "usermessages", session.get("language", "fr")
                    ),
                )

            with conn.cursor() as cursor:
                cursor.execute(
                    "UPDATE utilisateurs SET name = %s, familyName = %s, email =%s, password =%s WHERE email = %s",
                    (newName, newFamilyName, newEmail, generate_password_hash(newPassword), session["email"]),
                )

                conn.commit()
                conn.close()

                session["name"] = newName
                session["familyName"] = newFamilyName
                session["email"] = newEmail

                return render_template(
                    "users/profile.html",
                    prenom=newName,
                    nom=newFamilyName,
                    email=newEmail,
                    password=newPassword,
                )

        else:
            return render_template(
                "users/profileEdit.html",
                prenom=session["name"],
                nom=session["familyName"],
                email=email,
                password=password,
            )
    else:
        return redirect(url_for("users.connection"))


def generatePasswordPage():
    """
    Génère un mot de passe aléatoire de 16 caractères avec au moins une majuscule,
    une minuscule, un chiffre, et un caractère spécial.
    """
    password = generatePassword()
    return render_template("users/generatePassword.html", password=password)


def forgotPassword():
    """
    Permet à un utilisateur de recevoir son mot de passe par mail en donnant son adresse mail
    """
    if request.method == "POST":
        email = request.form["email"]

        if emailExist(email):
            conn = getDbConnection()
            with conn.cursor() as cursor:
                cursor.execute(
                    "SELECT password FROM utilisateurs WHERE email = %s", email
                )
                result = cursor.fetchone()

                cursor.close()
                conn.close()

                if result:
                    password = result[0]
                else:
                    return render_template(
                        "users/forgotPassword.html",
                        error_message=getMessage(
                            "errorPasswordNotExist",
                            "usermessages",
                            session.get("language", "fr"),
                        ),
                    )
                sendEmail(
                    email,
                    "Dragons HandiSport Mot de passe",
                    f"Votre mot de passe est : {password}",
                    None,
                )

                return render_template(
                    "users/forgotPassword.html",
                    success_message=getMessage(
                        "successPasswordSent",
                        "usermessages",
                        session.get("language", "fr"),
                    ),
                )
        else:
            return render_template(
                "users/forgotPassword.html",
                error_message=getMessage(
                    "errorEmailNotExist", "usermessages", session.get("language", "fr")
                ),
            )

    elif request.method == "GET":
        return render_template("users/forgotPassword.html")


def manageUsers():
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
    if request.method == "POST":
        filtres = {
            "newsletter": request.form.get("newsletter", "off"),
            "resultat": request.form.get("resultat", "off"),
            "droits": request.form.get("droits", "off"),
            "nom": request.form.get("nom", "off"),
            "mail": request.form.get("mail", "off"),
            "all": request.form.get("all", "off"),
        }

        conditions = []
        if filtres["newsletter"] == "on":
            conditions.append("newsletter=1")
        if filtres["resultat"] == "on":
            conditions.append("results=1")
        if filtres["droits"] == "on":
            conditions.append("role>=1")

        where_clause = f" WHERE {' AND '.join(conditions)}" if conditions else ""

        if filtres["nom"] == "on":
            order_by = "ORDER BY familyName ASC"
        elif filtres["mail"] == "on":
            order_by = "ORDER BY email ASC"
        else:
            order_by = "ORDER BY id ASC"

        conn = getDbConnection()
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT id, name, familyName, email, newsletter, results, role FROM utilisateurs"
            )

            roles = cursor.fetchall()

            cursor.execute(
                f"SELECT id, name, familyName, email, newsletter, results, role FROM utilisateurs{where_clause} {order_by}"
            )
            utilisateurs = cursor.fetchall()

            cursor.close()
            conn.close()

        roles_dict = {
            row[3]: {"admin": row[6] == 1, "owner": row[6] == 2} for row in roles
        }

        return render_template(
            "users/manageUsers.html", utilisateurs=utilisateurs, role=roles_dict
        )

    else:
        conn = getDbConnection()
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT id, name, familyName, email, newsletter, results, role FROM utilisateurs"
            )
            utilisateurs = cursor.fetchall()

            cursor.execute(
                "SELECT id, name, familyName, email, newsletter, results, role FROM utilisateurs"
            )
            roles = cursor.fetchall()

            cursor.close()
            conn.close()

        roles_dict = {
            row[3]: {"admin": row[6] == 1, "owner": row[6] == 2} for row in roles
        }

        return render_template(
            "users/manageUsers.html", utilisateurs=utilisateurs, role=roles_dict
        )


def deleteUser():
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
    if request.method == "POST":
        usersId = request.form["ident"]

        if usersId:
            conn = getDbConnection()
            with conn.cursor() as cursor:
                cursor.execute("DELETE FROM utilisateurs WHERE id = %s", usersId)

                conn.commit()

                cursor.close()
                conn.close()

        return redirect(url_for("userPage"))
    else:
        return render_template("users/confirmationSuppr.html")


def deleteUserConfirmation(usersId):
    return render_template("users/confirmationSuppr.html", utilisateur_id=usersId)


def logout():
    """
    Permet à un utilisateur de se déconnecter
    """
    session.clear()
    return redirect(url_for("users.connection"))
