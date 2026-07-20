from django.shortcuts import (
    render,
    redirect,
)

from django.contrib.auth import (
    authenticate,
    login,
    logout,
)

from django.contrib.auth.decorators import (
    login_required,
)


# DJANGO REST FRAMEWORK IMPORTS

from rest_framework import (
    viewsets,
    status,
)

from rest_framework.decorators import (
    api_view,
)

from rest_framework.response import (
    Response,
)


# MODEL IMPORTS

from .models import (
    Fresher,
    DailyProgress,
    Assignment,
    Project,
)


# FORM IMPORTS

from .forms import (
    FresherForm,
    ProgressForm,
    AssignmentForm,
    ProjectForm,
)


# SERIALIZER IMPORTS

from .serializers import (
    FresherSerializer,
    ProgressSerializer,
    AssignmentSerializer,
    ProjectSerializer,
)


# MONGODB IMPORT

from .mongodb import (
    freshers_collection,
    progress_collection,
    assignments_collection,
    projects_collection,
)


# ==================================
# LOGIN
# ==================================

def login_page(request):

    message = ""

    if request.method == "POST":

        username = request.POST.get(
            "username"
        )

        password = request.POST.get(
            "password"
        )

        user = authenticate(
            request,
            username=username,
            password=password,
        )

        if user is not None:

            login(
                request,
                user,
            )

            return redirect(
                "dashboard"
            )

        message = (
            "Invalid username or password"
        )

    return render(
        request,
        "login.html",
        {
            "message": message
        },
    )


# ==================================
# LOGOUT
# ==================================

def logout_page(request):

    logout(request)

    return redirect(
        "login"
    )


# ==================================
# DASHBOARD
# ==================================

@login_required
def dashboard(request):

    data = {

    "freshers": freshers_collection.count_documents({}),
    "progress": progress_collection.count_documents({}),
        "assignments": assignments_collection.count_documents({}),
        "projects": projects_collection.count_documents({}),

    }

    return render(
        request,
        "dashboard.html",
        data,
    )


# ==================================
# FRESHER REGISTRATION
# ==================================

@login_required
def register(request):

    form = FresherForm(request.POST or None)

    if form.is_valid():

        # Save in SQLite
        form.save()

        data = form.cleaned_data

        # Save in MongoDB
        freshers_collection.insert_one({

            "employee_id": data["employee_id"],
            "name": data["name"],
            "email": data["email"],
            "phone": data["phone"],
            "technology": data["technology"],
            "batch": data["batch"],
            "joining_date": str(data["joining_date"])

        })

        return redirect("dashboard")

    return render(request, "register.html", {"form": form})

# ==================================
# DAILY PROGRESS
# ==================================

@login_required
def progress(request):

    form = ProgressForm(request.POST or None)

    if form.is_valid():

        data = form.cleaned_data

        progress_collection.insert_one({

            "fresher": data["fresher"].name,
            "employee_id": data["fresher"].employee_id,
            "date": str(data["date"]),
            "topic": data["topic"],
            "hours": data["hours"],
            "tasks": data["tasks"],
            "challenges": data["challenges"]

        })

        return redirect("dashboard")

    return render(request, "progress.html", {"form": form})

# ==================================
# ASSIGNMENT
# ==================================

@login_required
def assignment(request):

    form = AssignmentForm(request.POST or None)

    if form.is_valid():

        data = form.cleaned_data

        assignments_collection.insert_one({

            "employee_id": data["fresher"].employee_id,
            "name": data["fresher"].name,
            "assignment_name": data["assignment_name"],
            "github_link": data["github_link"],
            "status": data["status"]

        })

        return redirect("dashboard")

    return render(
        request,
        "assignment.html",
        {
            "form": form
        },
    )


# ==================================
# PROJECT TRACKER
# ==================================

@login_required
def project(request):

    form = ProjectForm(request.POST or None)

    if form.is_valid():

        data = form.cleaned_data

        projects_collection.insert_one({

            "employee_id": data["fresher"].employee_id,
            "name": data["fresher"].name,
            "project_name": data["project_name"],
            "technology": data["technology"],
            "progress": data["progress"],
            "github_link": data["github_link"]

        })

        return redirect("dashboard")

    return render(
        request,
        "project.html",
        {
            "form": form
        },
    )

# ==================================
# DJANGO REST APIs
# ==================================

class FresherAPI(
    viewsets.ModelViewSet
):

    queryset = (
        Fresher.objects.all()
    )

    serializer_class = (
        FresherSerializer
    )


class ProgressAPI(
    viewsets.ModelViewSet
):

    queryset = (
        DailyProgress.objects.all()
    )

    serializer_class = (
        ProgressSerializer
    )


class AssignmentAPI(
    viewsets.ModelViewSet
):

    queryset = (
        Assignment.objects.all()
    )

    serializer_class = (
        AssignmentSerializer
    )


class ProjectAPI(
    viewsets.ModelViewSet
):

    queryset = (
        Project.objects.all()
    )

    serializer_class = (
        ProjectSerializer
    )


# ==================================
# MONGODB FRESHER API
# ==================================

@api_view(["GET", "POST", "PUT", "PATCH", "DELETE"])
def mongo_fresher_api(request, employee_id=None):

    # ---------------- POST ----------------

    if request.method == "POST":

        fresher_data = {
            "employee_id": request.data.get("employee_id"),
            "name": request.data.get("name"),
            "email": request.data.get("email"),
            "phone": request.data.get("phone"),
            "technology": request.data.get("technology"),
            "batch": request.data.get("batch"),
            "joining_date": request.data.get("joining_date"),
        }

        result = freshers_collection.insert_one(fresher_data)

        fresher_data["_id"] = str(result.inserted_id)

        return Response(
            {
                "message": "Fresher added",
                "data": fresher_data
            },
            status=status.HTTP_201_CREATED
        )

    # ---------------- GET ----------------

    elif request.method == "GET":

        freshers = []

        for fresher in freshers_collection.find():

            fresher["_id"] = str(fresher["_id"])

            freshers.append(fresher)

        return Response(freshers)

    # ---------------- PUT ----------------

    elif request.method == "PUT":

        result = freshers_collection.update_one(

            {"employee_id": employee_id},

            {
                "$set": {

                    "name": request.data.get("name"),

                    "email": request.data.get("email"),

                    "phone": request.data.get("phone"),

                    "technology": request.data.get("technology"),

                    "batch": request.data.get("batch"),

                    "joining_date": request.data.get("joining_date"),

                }

            }

        )

        if result.modified_count > 0:

            return Response({"message": "Updated Successfully"})

        return Response({"message": "Employee Not Found"})

    # ---------------- PATCH ----------------

    elif request.method == "PATCH":

        update_data = {}

        for key, value in request.data.items():

            update_data[key] = value

        result = freshers_collection.update_one(

            {"employee_id": employee_id},

            {"$set": update_data}

        )

        if result.modified_count > 0:

            return Response({"message": "Partially Updated"})

        return Response({"message": "Employee Not Found"})

    # ---------------- DELETE ----------------

    elif request.method == "DELETE":

        result = freshers_collection.delete_one(

            {"employee_id": employee_id}

        )

        if result.deleted_count > 0:

            return Response({"message": "Deleted Successfully"})

        return Response({"message": "Employee Not Found"})
# Create your views here.
@api_view(["GET", "POST", "PUT", "PATCH", "DELETE"])
def mongo_progress_api(request, employee_id=None):

    if request.method == "POST":

        data = {
            "employee_id": request.data.get("employee_id"),
            "fresher": request.data.get("fresher"),
            "date": request.data.get("date"),
            "topic": request.data.get("topic"),
            "hours": request.data.get("hours"),
            "tasks": request.data.get("tasks"),
            "challenges": request.data.get("challenges"),
        }

        result = progress_collection.insert_one(data)

        data["_id"] = str(result.inserted_id)

        return Response(data, status=status.HTTP_201_CREATED)

    elif request.method == "GET":

        progress = []

        for item in progress_collection.find():

            item["_id"] = str(item["_id"])

            progress.append(item)

        return Response(progress)

    elif request.method == "PUT":

        result = progress_collection.update_one(

            {"employee_id": employee_id},

            {"$set": request.data}

        )

        if result.modified_count:

            return Response({"message":"Updated Successfully"})

        return Response({"message":"Employee Not Found"})

    elif request.method == "PATCH":

        result = progress_collection.update_one(

            {"employee_id": employee_id},

            {"$set": request.data}

        )

        if result.modified_count:

            return Response({"message":"Partially Updated"})

        return Response({"message":"Employee Not Found"})

    elif request.method == "DELETE":

        result = progress_collection.delete_one(

            {"employee_id": employee_id}

        )

        if result.deleted_count:

            return Response({"message":"Deleted Successfully"})

        return Response({"message":"Employee Not Found"})
    

@api_view(["GET", "POST", "PUT", "PATCH", "DELETE"])
def mongo_assignment_api(request, employee_id=None):

    if request.method == "POST":

        data = {
            "employee_id": request.data.get("employee_id"),
            "name": request.data.get("name"),
            "assignment_name": request.data.get("assignment_name"),
            "github_link": request.data.get("github_link"),
            "status": request.data.get("status"),
        }

        result = assignments_collection.insert_one(data)

        data["_id"] = str(result.inserted_id)

        return Response(data, status=status.HTTP_201_CREATED)

    elif request.method == "GET":

        assignments=[]

        for item in assignments_collection.find():

            item["_id"]=str(item["_id"])

            assignments.append(item)

        return Response(assignments)

    elif request.method=="PUT":

        result=assignments_collection.update_one(

            {"employee_id":employee_id},

            {"$set":request.data}

        )

        if result.modified_count:

            return Response({"message":"Updated Successfully"})

        return Response({"message":"Employee Not Found"})

    elif request.method=="PATCH":

        result=assignments_collection.update_one(

            {"employee_id":employee_id},

            {"$set":request.data}

        )

        if result.modified_count:

            return Response({"message":"Partially Updated"})

        return Response({"message":"Employee Not Found"})

    elif request.method=="DELETE":

        result=assignments_collection.delete_one(

            {"employee_id":employee_id}

        )

        if result.deleted_count:

            return Response({"message":"Deleted Successfully"})

        return Response({"message":"Employee Not Found"})

@api_view(["GET", "POST", "PUT", "PATCH", "DELETE"])
def mongo_project_api(request, employee_id=None):

    if request.method=="POST":

        data={

            "employee_id":request.data.get("employee_id"),
            "name":request.data.get("name"),
            "project_name":request.data.get("project_name"),
            "technology":request.data.get("technology"),
            "progress":request.data.get("progress"),
            "github_link":request.data.get("github_link"),

        }

        result=projects_collection.insert_one(data)

        data["_id"]=str(result.inserted_id)

        return Response(data,status=status.HTTP_201_CREATED)

    elif request.method=="GET":

        projects=[]

        for item in projects_collection.find():

            item["_id"]=str(item["_id"])

            projects.append(item)

        return Response(projects)

    elif request.method=="PUT":

        result=projects_collection.update_one(

            {"employee_id":employee_id},

            {"$set":request.data}

        )

        if result.modified_count:

            return Response({"message":"Updated Successfully"})

        return Response({"message":"Employee Not Found"})

    elif request.method=="PATCH":

        result=projects_collection.update_one(

            {"employee_id":employee_id},

            {"$set":request.data}

        )

        if result.modified_count:

            return Response({"message":"Partially Updated"})

        return Response({"message":"Employee Not Found"})

    elif request.method=="DELETE":

        result=projects_collection.delete_one(

            {"employee_id":employee_id}

        )

        if result.deleted_count:

            return Response({"message":"Deleted Successfully"})

        return Response({"message":"Employee Not Found"})