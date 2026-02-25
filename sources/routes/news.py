import base64
from datetime import datetime
from flask import session, render_template, request, Blueprint
from utils import getMessage, getDbConnection

news = Blueprint("news", __name__)


def addNews():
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

    if request.method == "GET":
        return render_template("news/addNews.html")

    elif request.method == "POST":
        title = request.form.get("title")
        content = request.form.get("content")
        image = request.files.get("image")
        date = datetime.now()

        conn = getDbConnection()
        with conn.cursor() as cursor:

            cursor.execute(
                "INSERT INTO actualites (title, content, image, created_at) VALUES (%s, %s, %s, %s)",
                (title, content, image.read(), date),
            )
            cursor.commit()

            cursor.close()
            conn.close()

            return render_template(
                "news/addNews.html",
                success_message=getMessage(
                    "successNews", "newsMessages", session.get("language", "fr")
                ),
            )


def newsPage():
    connection = getDbConnection()
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT id, title, image, created_at FROM actualites ORDER BY created_at DESC"
        )

        columns = [desc[0] for desc in cursor.description]
        news_list = [dict(zip(columns, row)) for row in cursor.fetchall()]

    for actu in news_list:
        if actu["image"]:
            actu["image_base64"] = base64.b64encode(actu["image"]).decode("ascii")
        else:
            actu["image_base64"] = None

    cursor.close()
    connection.close()

    return render_template("news/news.html", news_list=news_list)


def newsDetail(id):
    try:
        connection = getDbConnection()
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT id, title, content, image, created_at FROM actualites WHERE id = %s",
                id,
            )

            result = cursor.fetchone()

            cursor.close()
            connection.close()
        if result:
            news_detail = {
                "id": result[0],
                "title": result[1],
                "content": result[2],
                "image": result[3],
                "created_at": result[4],
                "image_base64": (
                    base64.b64encode(result[3]).decode("ascii") if result[3] else None
                ),
            }
            return render_template(
                "news/newsDetails.html",
                page_title="Actualités",
                news_detail=news_detail,
            )
        else:
            return render_template(
                "news/newsDetails.html",
                page_title="Actualités",
                error_message=getMessage(
                    "errorNewsNotExist", "newsMessages", session.get("language", "fr")
                ),
            )
    except Exception as e:
        return render_template(
            "news/newsDetails.html",
            page_title="Actualités",
            error_message=getMessage(
                "errorServer", "globalmessages", session.get("language", "fr")
            ).format(str(e)),
        )
