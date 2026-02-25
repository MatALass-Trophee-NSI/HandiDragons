from flask import render_template, request, session, Blueprint
from utils import getDbConnection, getMessage, sendEmail

application = Blueprint("application", __name__)


@application.route("/application", methods=["GET", "POST"])
def submitApplication():
    if request.method == "GET":
        return render_template(
            "application/application.html", page_title="DEVENEZ UN DRAGON"
        )

    elif request.method == "POST":
        name = f"{session.get("name")} {session.get("familyName")}"
        email = session.get("email")
        phone = request.form.get("phone")
        role = request.form.get("role")
        message = request.form.get("message")

        if not name or not email or not role:
            return render_template(
                "application/application.html",
                error_message=getMessage(
                    "errorNoField", "globalmessages", session.get("language", "fr")
                ),
            )

        connection = getDbConnection()
        with connection.cursor() as cursor:
            cursor.execute(
                "INSERT INTO applications (name, email, phone, role, message) VALUES (%s, %s, %s, %s, %s)",
                (name, email, phone, role, message),
            )
            connection.commit()
            cursor.close()
            connection.close()

        return render_template(
            "application/application.html",
            success_message=getMessage(
                "successApplication",
                "applicationMessages",
                session.get("language", "fr"),
            ),
        )


@application.route("/admin/applications", methods=["GET"])
def getApplications():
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
    connection = getDbConnection()
    with connection.cursor() as cursor:
        cursor.execute("SELECT * FROM applications ORDER BY created_at DESC")
        applications = cursor.fetchall()
    cursor.close()
    connection.close()
    return render_template(
        "application/manageApplications.html", applications=applications
    )


@application.route("/admin/applications/<int:applicationId>", methods=["POST"])
def manageApplications(applicationId):
    if (
        session.get("role", 0) == 0
        or session.get("role", 0) == 3
        or session.get("role", 0) == 4
    ):
        return render_template(
            "users/login.html",
            page_title="Connexion",
            error_message=getMessage(
                "accessDenied", "globalmessages", session.get("language", "fr")
            ),
        )

    status = request.form.get("status")
    if status not in ["accept", "reject"]:
        return "Statut invalide.", 400

    connection = getDbConnection()
    with connection.cursor() as cursor:
        cursor.execute("SELECT * FROM applications WHERE id = %s", applicationId)
        application = cursor.fetchone()

        if not application:
            return "Demande non trouvée.", 404

        cursor.execute("DELETE FROM applications WHERE id = %s", applicationId)

        cursor.execute(
            "UPDATE utilisateurs SET role = %s WHERE email = %s",
            (application[4], session["email"]),
        )

    connection.commit()
    cursor.close()
    connection.close()

    role_map = {
        3: "bénévole",
        4: "partenaire",
    }

    role = role_map.get(application[4])
    if status == "accept":
        subject = getMessage(
            "subjectAccept", "applicationMessages", session.get("language", "fr")
        )
        body = getMessage(
            "bodyAccept", "applicationMessages", session.get("language", "fr")
        ).format(role)
    else:
        subject = getMessage(
            "subjectReject", "applicationMessages", session.get("language", "fr")
        )
        body = getMessage(
            "bodyReject", "applicationMessages", session.get("language", "fr")
        ).format(role)

    recipient = application[2]

    sendEmail([recipient], subject, body, None)

    return render_template(
        "application/manageApplications.html",
        success_message=getMessage(
            "successAdminApplication",
            "applicationMessages",
            session.get("language", "fr"),
        ).format(status),
    )
