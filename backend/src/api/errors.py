from flask import jsonify


def register_error_handlers(app):
    @app.errorhandler(404)
    def resource_not_found(e):
        return jsonify(error=str(e or "Resource not found")), 404

    @app.errorhandler(429)
    def too_many_requests(e):
        # JSON like the other error replies (F26); the limiter adds the
        # Retry-After header (seconds to wait) to this response itself
        return jsonify(error=f"Too many requests ({e.description}). Please wait and try again.",
                       reason="rate_limited"), 429

    @app.errorhandler(500)
    def internal_server_error(e):
        return jsonify(error="An internal application error occurred."), 500
