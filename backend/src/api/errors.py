from flask import jsonify


def register_error_handlers(app):
    @app.errorhandler(404)
    def resource_not_found(e):
        return jsonify(error=str(e or "Resource not found")), 404

    @app.errorhandler(500)
    def internal_server_error(e):
        return jsonify(error="An internal application error occurred."), 500
