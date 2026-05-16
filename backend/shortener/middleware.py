import time
from django.core.cache import cache
from django.http import JsonResponse

class RateLimitMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.path != "/api/shorten/":
            return self.get_response(request)

        ip = request.META.get("REMOTE_ADDR") or "unknown"
        cache_key = f"rate_limit_{ip}"
        data = cache.get(cache_key)
        now = time.time()

        if data is None:
            cache.set(cache_key, {"count": 1, "window_start": now}, timeout=60)
        else:
            count = data["count"]
            window_start = data["window_start"]
            elapsed = now - window_start

            if elapsed > 60:
                cache.set(cache_key, {"count": 1, "window_start": now}, timeout=60)
            else:
                if count >= 5:
                    retry_after = int(60 - elapsed)
                    return JsonResponse(
                        {"error": "Rate limit exceeded", "retry_after": retry_after},
                        status=429,
                    )

                cache.set(cache_key, {"count": count + 1, "window_start": window_start}, timeout=60)

        response = self.get_response(request)
        return response
