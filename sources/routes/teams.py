import base64
from datetime import datetime

import pymysql
from flask import (
    render_template,
    Blueprint,
    session,
    request,
    jsonify,
    redirect,
    url_for,
)
from pymysql.cursors import DictCursor

from utils import getDbConnection, getMessage, getProfileData

teams = Blueprint("teams", __name__)


def manageTeams():
    """
    Affiche la liste des équipes.
    """
    if session.get("role", 0) in [0, 3, 4]:
        return render_template(
            "users/login.html",
            error_message=getMessage(
                "accessDenied", "globalmessages", session.get("language", "fr")
            ),
        )

    conn = getDbConnection()
    with conn.cursor() as cursor:

        cursor.execute("SELECT COUNT(*) FROM joueurs")
        playersCount = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM staff")
        staffCount = cursor.fetchone()[0]

    conn.close()

    return render_template(
        "teams/manageTeam.html", players=playersCount, staffs=staffCount
    )


@teams.route("/staff")
def staff():
    """
    Affiche la liste des membres du staff
    """
    conn = getDbConnection()
    with conn.cursor(DictCursor) as cursor:
        cursor.execute("SELECT * FROM staff")
        staffList = cursor.fetchall()

        cursor.close()
        conn.close()

        for staffMember in staffList:
            staffMember["image_base64"] = base64.b64encode(staffMember["image"]).decode(
                "ascii"
            )
        return render_template("teams/staff.html", staff=staffList)


def teamsPage():
    """
    Sépare les joueurs par équipe
    """
    conn = getDbConnection()
    with conn.cursor(DictCursor) as cursor:

        cursor.execute("SELECT * FROM joueurs WHERE team = '1'")
        team1 = cursor.fetchall()

        cursor.execute("SELECT * FROM joueurs WHERE team = '2'")
        team2 = cursor.fetchall()

        conn.close()

        if isinstance(team1, tuple):
            team1 = list(team1)
        if isinstance(team2, tuple):
            team2 = list(team2)

        all_players = team1 + team2
        for player in all_players:
            player["image_base64"] = base64.b64encode(player["image"]).decode("ascii")

        return render_template("teams/teams.html", team1=team1, team2=team2)


def addPlayer():
    """
    Gère l'ajout d'un joueur.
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
        team = request.form["team"]
        birthday = request.form["birthday"]
        height = request.form["height"]
        weight = request.form["weight"]
        instagram = request.form.get("instagram", None)
        facebook = request.form.get("facebook", None)
        twitter = request.form.get("twitter", None)
        image = request.files.get("image", None)

        if not (name and team and birthday and height and weight and image):
            return render_template(
                "teams/addPlayer.html",
                error_message=getMessage(
                    "missingFields", "globalmessages", session.get("language", "fr")
                ),
            )

        image_data = image.read()

        birthday_date = datetime.strptime(birthday, "%Y-%m-%d")

        conn = getDbConnection()
        with conn.cursor() as cursor:

            cursor.execute(
                "INSERT INTO joueurs (name, image, instagram, facebook, twitter, team, birthday, height, weight) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)",
                (
                    name,
                    image_data,
                    instagram,
                    facebook,
                    twitter,
                    team,
                    birthday_date,
                    height,
                    weight,
                ),
            )

            conn.commit()

            cursor.close()
            conn.close()

        return render_template(
            "teams/addPlayer.html",
            success_message=getMessage(
                "playerAdded", "playerMessages", session.get("language", "fr")
            ),
        )
    elif request.method == "GET":
        return render_template("teams/addPlayer.html")


def playerProfile(playerId):
    """
    Affiche le profil d'un joueur.
    """
    try:
        player = getProfileData("joueurs", playerId)
        return render_template("teams/playerProfile.html", player=player)
    except Exception as e:
        return render_template(
            "teams/playerProfile.html",
            error_message=getMessage(
                "errorServer", "globalmessages", session.get("language", "fr")
            ).format(str(e)),
        )


def editPlayer():
    """
    Affiche la liste des joueurs, permet leur modification et suppression.
    """
    if session.get("role", 0) in [0, 3, 4]:
        return render_template(
            "users/login.html",
            error_message=getMessage(
                "accessDenied", "globalmessages", session.get("language", "fr")
            ),
        )

    conn = getDbConnection()
    with conn.cursor(DictCursor) as cursor:
        if request.method == "POST":
            playerId = request.form.get("playerId")

            if "delete" in request.form:
                cursor.execute("DELETE FROM joueurs WHERE id = %s", playerId)
                conn.commit()
                return redirect(url_for("teams.editPlayer"))

            name = request.form.get("name")
            instagram = request.form.get("instagram")
            facebook = request.form.get("facebook")
            twitter = request.form.get("twitter")
            team = request.form.get("team")
            birthday = request.form.get("birthday")
            weight = request.form.get("weight")
            height = request.form.get("height")

            sql = """
                UPDATE joueurs SET 
                    name = %s, instagram = %s, facebook = %s, twitter = %s, 
                    team = %s, birthday = %s, weight = %s, height = %s 
                WHERE id = %s
            """
            cursor.execute(
                sql,
                (
                    name,
                    instagram,
                    facebook,
                    twitter,
                    team,
                    birthday,
                    weight,
                    height,
                    playerId,
                ),
            )
            conn.commit()
            return redirect(url_for("teams.editPlayer"))

        cursor.execute("SELECT * FROM joueurs")
        playersList = cursor.fetchall()

    conn.close()

    for player in playersList:
        if player.get("image"):
            player["image_base64"] = base64.b64encode(player["image"]).decode("ascii")
        else:
            player["image_base64"] = None

    return render_template("teams/managePlayers.html", players=playersList)


def deletePlayer(playerId):
    """
    Supprime un joueur de la base de données.
    """
    if session.get("role", 0) in [0, 3, 4]:
        return jsonify({"success": False, "error": "Accès refusé"})

    conn = getDbConnection()
    with conn.cursor() as cursor:
        cursor.execute("DELETE FROM joueurs WHERE id = %s", playerId)
        conn.commit()

    conn.close()
    return jsonify({"success": True})


def addStaff():
    """
    Gère l'ajout d'un membre du staff.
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
        role = request.form["role"]
        birthday = request.form["birthday"]
        instagram = request.form.get("instagram", None)
        facebook = request.form.get("facebook", None)
        twitter = request.form.get("twitter", None)
        image = request.files.get("image", None)

        if not (name and birthday and role and image):
            return render_template(
                "teams/addStaff.html",
                error_message=getMessage(
                    "missingFields", "globalmessages", session.get("language", "fr")
                ),
            )

        image_data = image.read()

        birthday_date = datetime.strptime(birthday, "%Y-%m-%d")

        conn = getDbConnection()
        with conn.cursor() as cursor:

            cursor.execute(
                "INSERT INTO staff (name, image, role, instagram, facebook, twitter, birthday) VALUES (%s, %s, %s, %s, %s, %s, %s)",
                (name, image_data, role, instagram, facebook, twitter, birthday_date),
            )

            conn.commit()

            cursor.close()
            conn.close()

        return render_template(
            "teams/addStaff.html",
            success_message=getMessage(
                "staffAdded", "staffMessages", session.get("language", "fr")
            ),
        )

    return render_template("teams/addStaff.html")


def editStaff():
    """
    Affiche la liste des joueurs, permet leur modification et suppression.
    """
    if session.get("role", 0) in [0, 3, 4]:
        return render_template(
            "users/login.html",
            error_message=getMessage(
                "accessDenied", "globalmessages", session.get("language", "fr")
            ),
        )

    conn = getDbConnection()
    with conn.cursor(DictCursor) as cursor:
        if request.method == "POST":
            staffId = request.form.get("staffId")

            if "delete" in request.form:
                cursor.execute("DELETE FROM staff WHERE id = %s", staffId)
                conn.commit()
                return redirect(url_for("teams.editStaff"))

            name = request.form.get("name")
            instagram = request.form.get("instagram")
            facebook = request.form.get("facebook")
            twitter = request.form.get("twitter")
            role = request.form.get("role")
            birthday = request.form.get("birthday")

            sql = """
                UPDATE staff SET 
                    name = %s, instagram = %s, facebook = %s, twitter = %s, 
                    role = %s, birthday = %s
                WHERE id = %s
            """
            cursor.execute(
                sql, (name, instagram, facebook, twitter, role, birthday, staffId)
            )
            conn.commit()
            return redirect(url_for("teams.editStaff"))

        cursor.execute("SELECT * FROM staff")
        staffsList = cursor.fetchall()

    conn.close()

    for staff in staffsList:
        if staff.get("image"):
            staff["image_base64"] = base64.b64encode(staff["image"]).decode("ascii")
        else:
            staff["image_base64"] = None

    return render_template("teams/manageStaffs.html", staffs=staffsList)


def deleteStaff(staffId):
    """
    Supprime un joueur de la base de données.
    """
    if session.get("role", 0) in [0, 3, 4]:
        return jsonify({"success": False, "error": "Accès refusé"})

    conn = getDbConnection()
    with conn.cursor() as cursor:
        cursor.execute("DELETE FROM staff WHERE id = %s", staffId)
        conn.commit()

    conn.close()
    return jsonify({"success": True})


@teams.route("/staff/<int:staffId>")
def staffProfile(staffId):
    """
    Affiche le profil d'un membre du staff.
    """
    try:
        staff = getProfileData("staff", staffId)
        return render_template("teams/staffProfile.html", staff=staff)
    except Exception as e:
        return render_template(
            "teams/staffProfile.html",
            error_message=getMessage(
                "errorServer", "globalmessages", session.get("language", "fr")
            ).format(str(e)),
        )
