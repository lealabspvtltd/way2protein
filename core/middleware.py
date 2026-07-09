ADMIN_NO_CACHE_PATHS = (
    '/admin-login/',
    '/admin-portal/',
    '/admin-logout/',
)


class AdminNoCacheMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        if any(request.path.startswith(path) for path in ADMIN_NO_CACHE_PATHS):
            response['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
            response['Pragma'] = 'no-cache'
            response['Expires'] = '0'
        return response
