import os
from flask import session, request, render_template, url_for, redirect, Blueprint
from utils import getDbConnection, sendEmail

subscription = Blueprint("subscription", __name__)


@subscription.route("/abonnement/newsletter", methods=["GET", "POST"])
def subNewsletter():
    """
    Permet à un utilisateur de modifier son abonnement à la newsletter
    """
    if "email" in session:
        if session.get("newsletter") == 1:
            subscriptionStatus = True
        else:
            subscriptionStatus = False

        if request.method == "POST":
            if subscriptionStatus:
                session["newsletter"] = 0
                subscriptionStatus = False
            else:
                session["newsletter"] = 1
                subscriptionStatus = True

        if request.method == "POST":
            conn = getDbConnection()
            with conn.cursor() as cursor:
                cursor.execute(
                    "UPDATE utilisateurs SET newsletter = %s WHERE email = %s",
                    (session["newsletter"], session["email"]),
                )

                conn.commit()
                cursor.close()
                conn.close()

            return render_template(
                "subscription/newsletter.html", statut_abonnement=subscriptionStatus
            )
        elif request.method == "GET":
            return render_template(
                "subscription/newsletter.html", statut_abonnement=subscriptionStatus
            )
    else:
        return redirect(url_for("users.connection"))


def sendNewsLetter():
    if (
        session.get("role", 0) == 0
        or session.get("role", 0) == 3
        or session.get("role", 0) == 4
    ):
        return render_template(
            "users/login.html",
            error_message="Accès refusé. Vous n'avez pas l'autorisation.",
        )

    if request.method == "POST":
        conn = getDbConnection()
        with conn.cursor() as cursor:
            cursor.execute("SELECT email FROM utilisateurs WHERE newsletter=1")
            users = cursor.fetchall()

        destinataire = [u[0] for u in users]

        fichier = request.files.get("fichier")
        chemin_fichier = None

        if fichier and fichier.filename:
            chemin_fichier = os.path.join("uploads", fichier.filename)
            fichier.save(chemin_fichier)

        try:
            sendEmail(
                destinataire, "Newsletter", request.form["contenu"], chemin_fichier
            )

            if chemin_fichier:
                os.remove(chemin_fichier)

            return render_template("subscription/sendNewsletter.html", success=True)

        except Exception as e:
            return render_template(
                "subscription/sendNewsletter.html",
                error="Erreur lors de l'envoi de la newsletter.",
            )

    return render_template("subscription/sendNewsletter.html")


def subResults():
    """
    Permet à un utilisateur de modifier son abonnement aux résultats hebdomadaires
    """
    if "email" in session:
        if session.get("results") == 1:
            subscriptionStatus = True
        else:
            subscriptionStatus = False

        if request.method == "POST":
            if subscriptionStatus:
                session["results"] = 0
                subscriptionStatus = False
            else:
                session["results"] = 1
                subscriptionStatus = True

        if request.method == "POST":

            if request.method == "POST":
                conn = getDbConnection()
                with conn.cursor() as cursor:
                    cursor.execute(
                        "UPDATE utilisateurs SET results = %s WHERE email = %s",
                        (session["results"], session["email"]),
                    )

                    conn.commit()
                    cursor.close()
                    conn.close()

            return render_template(
                "subscription/results.html", statut_abonnement=subscriptionStatus
            )
        elif request.method == "GET":
            return render_template(
                "subscription/results.html", statut_abonnement=subscriptionStatus
            )
    else:
        return redirect(url_for("users.connection"))
