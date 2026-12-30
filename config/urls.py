
from django.contrib import admin
from django.contrib.staticfiles.urls import staticfiles_urlpatterns
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("accounts.urls")),
    path("yard/", include("yard.urls")),
    path("api/qa/", include("qa.console.backend.qa_console.urls")),
    path("freight/", include("freight.urls")),
    path("customs/", include("customs.urls")),
    path("finance/", include("finance.urls")),
    path("warehouse/", include("warehouse.urls")),
    path("security/", include("security.urls")),
    path("gate/", include("gate.urls")),

]

urlpatterns += staticfiles_urlpatterns()
