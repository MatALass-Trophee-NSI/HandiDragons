from datetime import datetime

from flask import Blueprint, request, session, render_template, redirect, url_for
from utils import getDbConnection, getMessage

matchs = Blueprint("matchs", __name__)


def addTeam():
    """
    Permet à un administrateur d'ajouter une équipe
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

        name = request.form.get("name")

        if not name:
            return render_template(
                "matches/addTeam.html",
                error_message="Veuillez renseigner le nom de l'équipe.",
            )

        connection = getDbConnection()
        with connection.cursor() as cursor:
            cursor.execute(
                "INSERT INTO teams (name, points, joues, gagnes, perdus, nuls, bonus) VALUES (%s, %s, %s, %s, %s, %s, %s)",
                (name, 0, 0, 0, 0, 0, 0),
            )
            connection.commit()
            connection.close()

        return render_template(
            "matches/addTeam.html",
            success_message="L'équipe a bien été ajoutée.",
        )

    elif request.method == "GET":
        return render_template("matches/addTeam.html")


def addMatch():
    """
    Permet à un administrateur d'ajouter un match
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

    connection = getDbConnection()
    with connection.cursor() as cursor:
        cursor.execute("SELECT DISTINCT name FROM teams")
        teams = [row[0] for row in cursor.fetchall()]
        connection.close()

    if request.method == "POST":
        startTime = request.form["startTime"]
        endTime = request.form["endTime"]

        if startTime >= endTime:
            return render_template(
                "matches/addMatch.html",
                error_message="L'heure de fin doit être après l'heure de début.",
                teams=teams,
            )

        if request.form["team1"] == request.form["team2"]:
            return render_template(
                "matches/addMatch.html",
                error_message="Les deux équipes doivent être différentes.",
                teams=teams,
            )

        connection = getDbConnection()
        with connection.cursor() as cursor:
            cursor.execute(
                "INSERT INTO matchs (team1, team2, score, date, startTime, endTime, place, updated, showed) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)",
                (
                    request.form["team1"],
                    request.form["team2"],
                    request.form["score"],
                    request.form["date"],
                    startTime,
                    endTime,
                    request.form["place"],
                    0,
                    1 if request.form.get("show") else 0,
                ),
            )
            connection.commit()
            connection.close()

        return render_template(
            "matches/addMatch.html",
            success_message="Le match a bien été ajouté.",
            teams=teams,
        )

    elif request.method == "GET":
        return render_template("matches/addMatch.html", teams=teams)


def editMatches():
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
        cursor.execute("SELECT * FROM matchs")
        matchs = cursor.fetchall()
        connection.close()

    if request.method == "POST":
        for match in matchs:
            match_id = match[0]
            team1 = request.form.get(f"team1_{match_id}")
            team2 = request.form.get(f"team2_{match_id}")
            score = request.form.get(f"score_{match_id}")
            date = request.form.get(f"date_{match_id}")
            startTime = request.form.get(f"startTime_{match_id}")
            endTime = request.form.get(f"endTime_{match_id}")
            place = request.form.get(f"place_{match_id}")
            show = request.form.get(f"show_{match_id}")

            connection = getDbConnection()
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    UPDATE matchs
                    SET team1 = %s, team2 = %s, score = %s, date = %s, startTime = %s, endTime = %s, place = %s, showed = %s
                    WHERE id = %s
                """,
                    (
                        team1,
                        team2,
                        score,
                        date,
                        startTime,
                        endTime,
                        place,
                        show,
                        match_id,
                    ),
                )
                connection.commit()
                connection.close()

        return redirect(
            url_for(
                "matchs.editMatches",
                success_message="Les matchs ont bien été mis à jour.",
            )
        )

    return render_template("matches/editMatches.html", matchs=matchs)


def deleteMatch(matchId):
    connection = getDbConnection()
    with connection.cursor() as cursor:
        cursor.execute("DELETE FROM matchs WHERE id = %s", (matchId,))
        connection.commit()

        cursor.execute("SELECT * FROM matchs")
        matchs = cursor.fetchall()
    connection.close()

    return render_template(
        "matches/editMatches.html",
        matchs=matchs,
        success_message="Le match a bien été supprimé.",
    )


def displayMatches():
    """
    Affiche les matchs triés par catégorie (terminés, en cours, à venir)
    """

    connection = getDbConnection()
    with connection.cursor() as cursor:
        cursor.execute("SELECT * FROM matchs WHERE showed = 1")
        matches = cursor.fetchall()
        connection.close()

    now = datetime.now()
    finishedMatches = []
    currentMatches = []
    upcomingMatches = []

    for match in matches:
        try:
            match_date = match[4]
            match_start_time = match[5]
            match_end_time = match[6]

            match_start_datetime = (
                datetime.combine(match_date, datetime.min.time()) + match_start_time
            )
            match_end_datetime = (
                datetime.combine(match_date, datetime.min.time()) + match_end_time
            )

            if match_end_datetime < now:
                finishedMatches.append(match)
            elif match_start_datetime <= now <= match_end_datetime:
                currentMatches.append(match)
            else:
                upcomingMatches.append(match)

        except Exception as e:
            continue

    if session.get("role", 0) in [0, 3, 4]:
        isAdmin = False
    else:
        isAdmin = True

    return render_template(
        "matches/matchs.html",
        finished_matches=finishedMatches,
        current_matches=currentMatches,
        upcoming_matches=upcomingMatches,
        isAdmin=isAdmin,
    )


def updateTeamStats():
    """
    Met à jour les statistiques des équipes après chaque match terminé,
    et évite de doubler les points en vérifiant si le match a déjà été traité.
    """
    connection = getDbConnection()
    now = datetime.now()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT id, team1, team2, score, date, endTime, updated FROM matchs WHERE updated = 0"
            )
            matches = cursor.fetchall()

            for match in matches:
                match_end_datetime = datetime.strptime(
                    f"{match[4]} {match[5]}", "%Y-%m-%d %H:%M:%S"
                )

                if match_end_datetime > now or not match[3]:
                    continue

                team1, team2 = match[1], match[2]
                score1, score2 = map(int, match[3].split("-"))

                cursor.execute(
                    """ 
                    UPDATE teams SET joues = joues + 1 WHERE name IN (%s, %s)
                """,
                    (team1, team2),
                )

                if score1 > score2:
                    cursor.execute(
                        "UPDATE teams SET points = points + 4, gagnes = gagnes + 1 WHERE name = %s",
                        (team1,),
                    )
                    cursor.execute(
                        "UPDATE teams SET perdus = perdus + 1 WHERE name = %s", (team2,)
                    )
                elif score1 < score2:
                    cursor.execute(
                        "UPDATE teams SET points = points + 4, gagnes = gagnes + 1 WHERE name = %s",
                        (team2,),
                    )
                    cursor.execute(
                        "UPDATE teams SET perdus = perdus + 1 WHERE name = %s", (team1,)
                    )
                else:
                    cursor.execute(
                        "UPDATE teams SET points = points + 2, nuls = nuls + 1 WHERE name IN (%s, %s)",
                        (team1, team2),
                    )

                if abs(score1 - score2) <= 7:
                    if score1 < score2:
                        cursor.execute(
                            "UPDATE teams SET points = points + 1, bonus = bonus + 1 WHERE name = %s",
                            (team1,),
                        )
                    else:
                        cursor.execute(
                            "UPDATE teams SET points = points + 1, bonus = bonus + 1 WHERE name = %s",
                            (team2,),
                        )

                if score1 >= score2 + 4:
                    cursor.execute(
                        "UPDATE teams SET points = points + 1, bonus = bonus + 1 WHERE name = %s",
                        (team1,),
                    )
                if score2 >= score1 + 4:
                    cursor.execute(
                        "UPDATE teams SET points = points + 1, bonus = bonus + 1 WHERE name = %s",
                        (team2,),
                    )

                cursor.execute(
                    "UPDATE matchs SET updated = 1 WHERE id = %s", (match[0],)
                )

        connection.commit()
    finally:
        connection.close()


@matchs.route("/classement")
def displayClassement():
    """
    Affiche le classement des équipes, avec un tri par défaut par points,
    et la possibilité de trier par d'autres critères (matchs joués, nuls, victoires, défaites).
    """
    updateTeamStats()

    connection = getDbConnection()
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT name, points, joues, gagnes, perdus, nuls, bonus 
                FROM teams
                ORDER BY points DESC, name ASC
                """
            )
            classement = cursor.fetchall()

            sort_by = request.args.get("sort_by", "points")

            column_indices = {
                "name": 0,
                "points": 1,
                "joues": 2,
                "gagnes": 3,
                "perdus": 4,
                "nuls": 5,
                "bonus": 6,
            }

            classement_trie = sorted(
                classement,
                key=lambda x: x[column_indices.get(sort_by, "points")],
                reverse=True,
            )

    finally:
        connection.close()

    return render_template("matches/classement.html", classement=classement_trie)
