"""
Cette fonction permet de créer une route pour chaque fonction de l'application,
on peut donc ajouter plusieurs routes à une meme page pour par exemple avoir une route pour chaque langue.
"""


def registerRoutes(
    routesNames: list[str],
    function: callable,
    methods: list[str] = None,
    blueprint=None,
):
    from main import app

    if methods is None:
        methods = ["GET"]

    if not blueprint:
        blueprint = app

    urlMap = app.url_map

    for route in routesNames:
        if not any(rule.rule == route for rule in urlMap.iter_rules()):
            blueprint.add_url_rule(route, view_func=function, methods=methods)


"""
Cette fonction contient toutes les routes de l'application que l'on souhaite ajouter, 
afin de les ajouter en une seule fois dans le fichier main.py.
"""


def registerAllRoutes():
    """
    Tous les imports sont fait ici pour éviter les problèmes de dépendances circulaires
    """
    from routes.home import base, confidentiality, homePage
    from routes.admin import addSponsor, sendMail, admin
    from routes.admin import addAdmin
    from routes.gallery import galerie, gallery, galleryAdmin
    from routes.matchs import (
        addMatch,
        matchs,
        displayMatches,
        addTeam,
        deleteMatch,
        editMatches,
    )
    from routes.messages import messages, editMessages, addMessages
    from routes.news import newsPage, news, newsDetail
    from routes.subscription import (
        sendNewsLetter,
        subscription,
        subNewsletter,
        subResults,
    )
    from routes.teams import (
        teams,
        manageTeams,
        teamsPage,
        addPlayer,
        playerProfile,
        editPlayer,
        deletePlayer,
        addStaff,
        editStaff,
        deleteStaff,
    )
    from routes.users import (
        becomeDragonPage,
        users,
        register,
        connection,
        profileEdit,
        profilePage,
        generatePasswordPage,
        forgotPassword,
        manageUsers,
        deleteUser,
        deleteUserConfirmation,
        logout,
    )

    """
    Enregistrement des routes ici seulement si la fonction nécessite plusieurs routes
    """

    registerRoutes(
        ["/", "/accueil", "/home"], homePage, blueprint=base, methods=["GET", "POST"]
    )
    registerRoutes(
        ["/confidentialites", "/confidentiality"], confidentiality, blueprint=base
    )

    """
    Admin
    """
    registerRoutes(
        ["/admin/ajouter/sponsor", "/admin/add/sponsor"],
        addSponsor,
        ["GET", "POST"],
        admin,
    )
    registerRoutes(
        ["/admin/envoyer/email", "/admin/send/email"], sendMail, ["GET", "POST"], admin
    )
    registerRoutes(
        [
            "/admin/ajouter/admin/<string:users_email>",
            "/admin/add/admin/<string:users_email>",
        ],
        addAdmin,
        ["GET", "POST"],
        admin,
    )

    """
    Gallerie
    """
    registerRoutes(["/galerie", "/gallery"], galerie, blueprint=gallery)
    registerRoutes(
        ["/admin/galerie", "/admin/gallery"], galleryAdmin, blueprint=gallery
    )

    """
    Matchs
    """
    registerRoutes(
        ["/admin/match/ajouter", "/admin/match/add"], addMatch, ["GET", "POST"], matchs
    )
    registerRoutes(
        ["/admin/equipe/ajouter", "/admin/team/add"], addTeam, ["GET", "POST"], matchs
    )
    registerRoutes(
        ["/admin/matchs/modifier", "/admin/matches/edit"],
        editMatches,
        ["GET", "POST"],
        matchs,
    )
    registerRoutes(
        ["/admin/match/supprimer/<int:matchId>", "/admin/match/delete/<int:matchId>"],
        deleteMatch,
        ["POST"],
        matchs,
    )
    registerRoutes(["/matchs", "/matches"], displayMatches, blueprint=matchs)

    """
    Messages
    """
    registerRoutes(
        ["/admin/ajouter/messages/<tableName>", "/admin/add/messages/<tableName>"],
        addMessages,
        ["GET", "POST"],
        messages,
    )
    registerRoutes(
        ["/admin/modifier/messages/<tableName>", "/admin/edit/messages/<tableName>"],
        editMessages,
        ["GET", "POST"],
        messages,
    )

    """
    Actualités
    """
    registerRoutes(["/actualites", "/news"], newsPage, blueprint=news)
    registerRoutes(
        ["/actualites/<int:id>", "/news/<int:id>"], newsDetail, blueprint=news
    )
    registerRoutes(
        ["/admin/ajouter/actualites", "/admin/add/news"],
        newsPage,
        ["GET", "POST"],
        news,
    )

    """
    Abonnements
    """
    registerRoutes(
        ["/admin/envoyer/newsletter", "/admin/send/newsletter"],
        sendNewsLetter,
        ["GET", "POST"],
        subscription,
    )
    registerRoutes(
        ["/abonnement/newsletter", "/subscription/newsletter"],
        subNewsletter,
        ["GET", "POST"],
        subscription,
    )
    registerRoutes(
        ["/abonnement/resultats", "/subscription/results"],
        subResults,
        ["GET", "POST"],
        subscription,
    )

    """
    Teams
    """
    registerRoutes(["/teams", "/equipes"], teamsPage, blueprint=teams)
    registerRoutes(["/admin/teams", "/admin/equipes"], manageTeams, blueprint=teams)
    registerRoutes(
        ["/admin/ajouter/joueur", "/admin/add/player"],
        addPlayer,
        ["GET", "POST"],
        teams,
    )
    registerRoutes(
        ["/joueur/<int:playerId>", "/player/<int:playerId>"],
        playerProfile,
        blueprint=teams,
    )
    registerRoutes(
        ["/admin/modifier/joueur", "/admin/edit/player"],
        editPlayer,
        ["GET", "POST"],
        teams,
    )
    registerRoutes(
        [
            "/admin/supprimer/joueur/<int:playerId>",
            "/admin/delete/player/<int:playerId>",
        ],
        deletePlayer,
        ["DELETE"],
        teams,
    )
    registerRoutes(
        ["/admin/ajouter/staff", "/admin/add/staff"], addStaff, ["GET", "POST"], teams
    )
    registerRoutes(
        ["/admin/modifier/staff", "/admin/edit/staff"],
        editStaff,
        ["GET", "POST"],
        teams,
    )
    registerRoutes(
        ["/admin/supprimer/staff/<int:staffId>", "/admin/delete/staff/<int:staffId>"],
        deleteStaff,
        ["DELETE"],
        teams,
    )

    """
    Utilisateurs
    """
    registerRoutes(
        ["/devenez_dragon", "/become_dragon"], becomeDragonPage, blueprint=users
    )
    registerRoutes(["/inscription", "/register"], register, ["GET", "POST"], users)
    registerRoutes(["/connexion", "/connection"], connection, ["GET", "POST"], users)
    registerRoutes(["/profil", "/profile"], profilePage, blueprint=users)
    registerRoutes(
        ["/profil/modifier", "/profile/edit"], profileEdit, ["GET", "POST"], users
    )
    registerRoutes(
        ["/generateur/motdepasse", "/password/generator"],
        generatePasswordPage,
        ["GET", "POST"],
        users,
    )
    registerRoutes(
        ["/motdepasse/oublie", "/password/forgot"],
        forgotPassword,
        ["GET", "POST"],
        users,
    )
    registerRoutes(
        ["/admin/liste/utilisateur", "/admin/list/users"],
        manageUsers,
        ["GET", "POST"],
        users,
    )
    registerRoutes(
        ["/admin/supprimer/utilisateur", "/admin/delete/user"],
        deleteUser,
        ["GET", "POST"],
        users,
    )
    registerRoutes(
        [
            "/admin/supprimer/utilisateur/confirmation/<int:usersId>",
            "/admin/delete/user/confirmation/<int:usersId>",
        ],
        deleteUserConfirmation,
        ["GET", "POST"],
        users,
    )
    registerRoutes(["/deconnexion", "/logout"], logout, blueprint=users)
