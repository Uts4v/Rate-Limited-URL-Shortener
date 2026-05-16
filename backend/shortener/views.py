import hashlib
import json
from datetime import timedelta

from django.core.exceptions import ValidationError
from django.core.validators import URLValidator
from django.db.models import Count
from django.db.models.functions import TruncDate
from django.http import JsonResponse
from django.shortcuts import redirect
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt

from .models import ShortURL, Click


@csrf_exempt
def shorten_url(request):

    if request.method != "POST":
        return JsonResponse({
            "error": "POST method required"
        }, status=405)

    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON"}, status=400)

    original_url = data.get("url")

    if not original_url:
        return JsonResponse({
            "error": "URL is required"
        }, status=400)

    original_url = original_url.strip()
    if "://" not in original_url:
        original_url = f"https://{original_url}"

    validator = URLValidator()
    try:
        validator(original_url)
    except ValidationError:
        return JsonResponse({"error": "Invalid URL"}, status=400)

    alias = hashlib.md5(
        original_url.encode()
    ).hexdigest()[:6]

    while ShortURL.objects.filter(alias=alias).exists():

        alias = hashlib.md5(
            (alias + original_url).encode()
        ).hexdigest()[:6]

    short_url = ShortURL.objects.create(
        alias=alias,
        original_url=original_url
    )

    return JsonResponse({
        "alias": short_url.alias,
        "short_url": f"http://localhost:8000/{short_url.alias}/"
    })


def redirect_url(request, alias):

    try:
        short_url = ShortURL.objects.get(alias=alias)
    except ShortURL.DoesNotExist:
        return JsonResponse({"error": "Not found"}, status=404)

    Click.objects.create(url=short_url)
    return redirect(short_url.original_url)


def analytics(request):

    if request.method != "GET":
        return JsonResponse({"error": "GET method required"}, status=405)

    alias = request.GET.get("alias")
    if alias:
        try:
            short_url = ShortURL.objects.get(alias=alias)
        except ShortURL.DoesNotExist:
            return JsonResponse({"error": "Not found"}, status=404)

        today = timezone.now().date()
        start_date = today - timedelta(days=6)

        clicks_by_day = (
            Click.objects.filter(url=short_url, timestamp__date__gte=start_date)
            .annotate(day=TruncDate("timestamp"))
            .values("day")
            .annotate(clicks=Count("id"))
            .order_by("day")
        )

        clicks_lookup = {item["day"]: item["clicks"] for item in clicks_by_day}

        chart_data = [
            {
                "date": (start_date + timedelta(days=i)).isoformat(),
                "clicks": clicks_lookup.get(start_date + timedelta(days=i), 0),
            }
            for i in range(7)
        ]

        return JsonResponse(
            {
                "alias": short_url.alias,
                "original_url": short_url.original_url,
                "total_clicks": short_url.clicks.count(),
                "chart_7_days": chart_data,
            }
        )

    urls = (
        ShortURL.objects.annotate(clicks_count=Count("clicks"))
        .values("alias", "original_url", "created_at", "clicks_count")
        .order_by("-created_at")
    )
    return JsonResponse({"results": list(urls)})
