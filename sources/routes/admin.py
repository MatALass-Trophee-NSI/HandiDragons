from flask import render_template, request, redirect, url_for, session, Blueprint, flash
import locale

from utils import getMessage, sendEmail, getDbConnection

admin = Blueprint("admin", __name__)


@admin.route("/admin")
def adminInterface():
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
    return render_template("admin/adminInterface.html")


def addAdmin(users_email):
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
    connexion = getDbConnection()
    cursor = connexion.cursor()
    try:
        cursor.execute("SELECT role FROM utilisateurs WHERE email = %s", users_email)
        resultat = cursor.fetchone()
        print(resultat)

        if resultat[0] == 1:
            cursor.execute(
                "UPDATE utilisateurs SET role = 0 WHERE email = %s", users_email
            )
        else:
            cursor.execute(
                "UPDATE utilisateurs set role = 1 WHERE email = %s", users_email
            )
            print(f"Utilisateur {users_email} ajouté comme admin.")
            destinataire = [users_email]
            sujet = "Félicitations, vous êtes désormais administrateur !"
            contenu = """Bonjour,

            Nous avons le plaisir de vous informer que vous avez été défini comme administrateur sur notre site. Ce nouveau rôle vous donne accès à des fonctionnalités avancées et à des outils pour contribuer à la gestion et à l'amélioration de la plateforme.

            Nous vous remercions pour votre implication et votre soutien. Si vous avez des questions concernant vos nouvelles responsabilités ou les outils à votre disposition, n'hésitez pas à nous contacter.

            Cordialement,
            L'équipe des Dragons Catalans Fauteuil"""
            sendEmail(destinataire, sujet, contenu, None)
        connexion.commit()
    except Exception as e:
        connexion.rollback()
        print(f"Erreur : {e}")
    finally:
        cursor.close()
        connexion.close()
    return redirect(url_for("adminPage"))


def addSponsor():
    """
    Gère l'ajout d'un sponsor avec un logo image stocké dans la base de données.
    """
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
        name = request.form["name"]
        site = request.form["site"]
        image = request.files["image"]
        if image:
            image_data = image.read()
            conn = getDbConnection()
            cur = conn.cursor()

            cur.execute(
                "INSERT INTO sponsors (name, logo, link) VALUES (%s, %s, %s)",
                (name, image_data, site),
            )
            conn.commit()
            cur.close()
            conn.close()

        return render_template("admin/addSponsor.html")
    elif request.method == "GET":
        return render_template("admin/addSponsor.html")


def sendMail():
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
        destinataire = request.form.get("destinataire")
        sujet = request.form.get("sujet")
        contenu = request.form.get("contenu")
        fichier = request.files.get("fichier")

        if not destinataire or not sujet or not contenu:
            return render_template(
                "admin/sendEmail.html", errorMessage="Veuillez remplir tous les champs."
            )

        try:
            sendEmail(destinataire, sujet, contenu, fichier)
            return render_template(
                "admin/sendEmail.html",
                succesMessage="L'email a été envoyé avec succès.",
            )
        except Exception as e:
            return render_template(
                "admin/sendEmail.html",
                errorMessage=f"Erreur lors de l'envoi de l'email : {e}",
            )

    return render_template("admin/sendEmail.html")
