import base64
from flask import render_template, Blueprint, request, session

from utils import getDbConnection, getMessage, sendEmail

base = Blueprint("base", __name__)


def homePage():
    """
    Page d'accueil du site
    """
    if request.method == "GET":
        conn = getDbConnection()
        with conn.cursor() as cursor:
            cursor.execute("SELECT name, logo, link FROM sponsors")
            sponsors = cursor.fetchall()

            cursor.execute(
                "SELECT id, title FROM actualites ORDER BY created_at DESC LIMIT 5"
            )
            newsList = cursor.fetchall()

            cursor.execute("SELECT image FROM gallery ORDER BY id DESC LIMIT 5")
            images = cursor.fetchall()

            cursor.close()
            conn.close()

            sponsorsList = []
            for sponsor in sponsors:
                sponsor_logo_base64 = (
                    base64.b64encode(sponsor[1]).decode("utf-8") if sponsor[1] else None
                )
                sponsorsList.append(
                    {
                        "name": sponsor[0],
                        "logo_base64": sponsor_logo_base64,
                        "link": sponsor[2],
                    }
                )

            imagesList = []
            for image in images:
                if image[0]:
                    imagesList.append(
                        {"image_base64": base64.b64encode(image[0]).decode("utf-8")}
                    )

            return render_template(
                "home.html", sponsors=sponsorsList, newsList=newsList, images=imagesList
            )

    elif request.method == "POST":
        email = request.form.get("email")

        if not email:
            return render_template(
                "home.html",
                error_message=getMessage(
                    "missingFields", "globalmessages", session.get("language", "fr")
                ),
            )

        conn = getDbConnection()
        with conn.cursor() as cursor:
            cursor.execute(
                "INSERT INTO utilisateurs (name, familyName, email, password, newsletter, results, role) VALUES (%s, %s, %s, %s, %s, %s, %s)",
                ("", "", email, "", 1, 0, 0),
            )
            conn.commit()
            cursor.close()
            conn.close()
        sendEmail(
            [email],
            "Inscription à la newsletter",
            f"Bonjour,\n\nMerci de vous être inscrit à notre newsletter.\n\nCordialement,\nL'équipe des Dragons Catalans Handi Rugby XIII",
            None,
        )

        return render_template(
            "home.html",
            success_message=getMessage(
                "successMessage", "subscriptionmessages", session.get("language", "fr")
            ),
        )


@base.route("/presentation")
def presentation():
    """
    Page de presentation du rugby handisport
    """

    return render_template("presentation.html", page_title="Présentation")


@base.route("/conditions")
def conditions():
    return render_template("conditions.html")


def confidentiality():
    return render_template("confidentiality.html")
