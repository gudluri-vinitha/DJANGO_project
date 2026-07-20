from django.urls import (

    path,

    include

)


from rest_framework.routers import (

    DefaultRouter

)


from . import views


router = DefaultRouter()


router.register(

    "freshers",

    views.FresherAPI

)


router.register(

    "progress",

    views.ProgressAPI

)


router.register(

    "assignments",

    views.AssignmentAPI

)


router.register(

    "projects",

    views.ProjectAPI

)


urlpatterns = [

    path(

        "",

        views.login_page,

        name="login"

    ),


    path(

        "logout/",

        views.logout_page,

        name="logout"

    ),


    path(

        "dashboard/",

        views.dashboard,

        name="dashboard"

    ),


    path(

        "register/",

        views.register,

        name="register"

    ),


    path(

        "progress/",

        views.progress,

        name="progress"

    ),


    path(

        "assignment/",

        views.assignment,

        name="assignment"

    ),


    path(

        "project/",

        views.project,

        name="project"

    ),


    path(

        "api/",

        include(

            router.urls

        ),
    ),
        path(
    "api/mongo/freshers/",
    views.mongo_fresher_api,
    name="mongo-fresher-api"
),

path(
    "api/mongo/freshers/<str:employee_id>/",
    views.mongo_fresher_api,
    name="mongo-fresher-detail"
),
path(
    "api/mongo/progress/",
    views.mongo_progress_api,
    name="mongo-progress-api"
),

path(
    "api/mongo/progress/<str:employee_id>/",
    views.mongo_progress_api,
    name="mongo-progress-detail"
),

path(
    "api/mongo/assignments/",
    views.mongo_assignment_api,
    name="mongo-assignment-api"
),

path(
    "api/mongo/assignments/<str:employee_id>/",
    views.mongo_assignment_api,
    name="mongo-assignment-detail"
),

path(
    "api/mongo/projects/",
    views.mongo_project_api,
    name="mongo-project-api"
),

path(
    "api/mongo/projects/<str:employee_id>/",
    views.mongo_project_api,
    name="mongo-project-detail"
),

]