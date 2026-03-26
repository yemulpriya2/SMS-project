
from django.urls import path
from SMS_app.views import *
urlpatterns = [
    path('login/', login_view, name="login"),
    path('signup/', signup_view, name="signup"),
    path('logout/', logout_view, name="logout"),
    path('home/', home_view ,name="home"),  
    path('Student/', get_All_student,name="display"),
    path('insert-one/', insert_student,name="add_student"),
    path('update-one/', update_student_no_pk, name="update_student_no_pk"),
    path('update-one/<int:pk>/', update_student,name="update_student"),
    path('delete-one/', delete_student_no_pk, name="delete_student_no_pk"),
    path('delete-one/<int:pk>/', delete_student,name="delete_student")
]

