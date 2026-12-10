import os
from flask import Flask, jsonify
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_jwt_extended import JWTManager
from src.config import Config

db = SQLAlchemy()
migrate = Migrate()


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Spans for /generate and LLM calls (F10); before the fork under --preload
    from src.tracing import init_tracing
    init_tracing()

    JWTManager(app)

    CORS(app,
         supports_credentials=True,
         origins=[app.config["FRONTEND_URL"]],
         )

    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)

    from src.api.auth.extensions import init_oauth
    from src.api.auth.limiter import init_limiter

    init_oauth(app)
    init_limiter(app)

    from src.api.auth.routes import auth_bp
    app.register_blueprint(auth_bp, url_prefix='/auth')

    # Register blueprints
    from src.api.v1.routes import routes_bp
    app.register_blueprint(routes_bp, url_prefix='/api')

    # Load the embedding model now, once per process, not on the first request (F4, F12)
    from src.agent.embeddings import warm_up
    warm_up()

    # Register error handlers
    from src.api.errors import register_error_handlers
    register_error_handlers(app)

    @app.route('/', methods=['GET'])
    def index():
        app.logger.info("Index route successfully accessed")
        return jsonify({
            "status": "success",
            "message": "EDUFLEX Backend!",
            "environment": os.environ.get('FLASK_ENV', 'production')
        }), 200

    # 404 Error handler returning JSON instead of default HTML
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({
            "status": "error",
            "message": "Resource not found"
        }), 404

    return app
