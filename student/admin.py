from django.contrib import admin

# Register your models here.
from .models import (

    Fresher,

    DailyProgress,

    Assignment,

    Project

)


admin.site.register(

    Fresher

)


admin.site.register(

    DailyProgress

)


admin.site.register(

    Assignment

)


admin.site.register(

    Project

)