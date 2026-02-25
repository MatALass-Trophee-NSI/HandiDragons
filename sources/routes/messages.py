from flask import Blueprint, session, render_template, redirect, url_for, request
from utils import getMessage, getAllMessages, updateMessage, addMessage, deleteMessage

messages = Blueprint("messages", __name__)


@messages.route("/admin/messages", methods=["GET", "POST"])
def controlMessages():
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

    tableNames = {
        "usermessages": "Utilisateurs",
        "globalmessages": "Global",
        "applicationmessages": "Applications",
        "newsmessages": "Actualités",
        "staffmessages": "Staff",
        "playermessages": "Joueurs",
        "gallerymessages": "Galerie",
        "subscriptionmessages": "Abonnements",
    }

    namesToTable = {label: table for table, label in tableNames.items()}

    if request.method == "POST":
        selectedName = request.form.get("tableName")
        selectedTable = namesToTable.get(selectedName, selectedName)
        action = request.form.get("actionType")

        if action == "add":
            return redirect(url_for("messages.addMessages", tableName=selectedTable))
        elif action == "edit":
            return redirect(url_for("messages.editMessages", tableName=selectedTable))

    return render_template(
        "messages/controlMessages.html", tableNames=list(tableNames.values())
    )


def addMessages(tableName):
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
        messageType = request.form.get("messageType")
        frenchMessageContent = request.form.get("frenchMessageContent")
        englishMessageContent = request.form.get("englishMessageContent")

        if not messageType or not frenchMessageContent or not englishMessageContent:
            return render_template(
                "messages/addMessages.html",
                tableName=tableName,
                error_message=getMessage(
                    "errorNoField", "globalmessages", session.get("language", "fr")
                ),
            )

        addMessage(messageType, tableName, frenchMessageContent, englishMessageContent)
        return render_template(
            "messages/addMessages.html",
            tableName=tableName,
            success_message=getMessage(
                "successMessage", "controlmessages", session.get("language", "fr")
            ),
        )

    return render_template("messages/addMessages.html", tableName=tableName)


def editMessages(tableName):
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

    messages = getAllMessages(tableName)

    if request.method == "POST":
        if "delete" in request.form:
            messageType = request.form.get("delete")
            deleteMessage(messageType, tableName)
        else:
            for messageType, old_french, old_english in messages:
                updatedFrench = request.form.get(f"message_fr_{messageType}")
                updatedEnglish = request.form.get(f"message_en_{messageType}")

                if updatedFrench or updatedEnglish:
                    updateMessage(
                        messageType=messageType,
                        tableName=tableName,
                        frenchMessage=updatedFrench,
                        englishMessage=updatedEnglish,
                    )

        return redirect(url_for("messages.editMessages", tableName=tableName))

    return render_template(
        "messages/editMessages.html", tableName=tableName, messages=messages
    )
