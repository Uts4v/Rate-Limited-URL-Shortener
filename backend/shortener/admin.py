from django.contrib import admin
from .models import ShortURL, Click
admin.site.site_title = "Welcome to URL Shortener Admin"

admin.site.register(ShortURL)
admin.site.register(Click)
# Change the large heading at the top of every page
admin.site.site_header = "Utsav"

# Change the welcome text on the admin index page
admin.site.index_title = "Welcome to the Dashboard"
