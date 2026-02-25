import base64
from flask import Blueprint, render_template, session, request
from utils import getDbConnection, getMessage

gallery = Blueprint("gallery", __name__)


def galerie():
    conn = getDbConnection()
    with conn.cursor() as cursor:

        cursor.execute("SELECT image FROM gallery")
        images = cursor.fetchall()

    conn.close()

    imagesList = []
    for image in images:
        if image[0]:
            imagesList.append(
                {"image_base64": base64.b64encode(image[0]).decode("utf-8")}
            )

    return render_template("gallery/gallery.html", images=imagesList)


def galleryAdmin():
    """
    Gère l'ajout d'images dans la galerie.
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
        image = request.files.get("image", None)
        if not image:
            return render_template(
                "gallery/manageGallery.html",
                error_message=getMessage(
                    "missingFields", "globalmessages", session.get("language", "fr")
                ),
            )

        conn = getDbConnection()
        with conn.cursor() as cursor:

            cursor.execute("INSERT INTO gallery (image) VALUES (%s)", image.read())

            conn.commit()

            cursor.close()
            conn.close()

        return render_template(
            "gallery/manageGallery.html",
            success_message=getMessage(
                "imageAdded", "galleryMessages", session.get("language", "fr")
            ),
        )

    return render_template("gallery/manageGallery.html")
