"""Punto de entrada: API REST + archivos estáticos del frontend."""
from flask import Flask, jsonify, request, send_from_directory

from config import Config, FRONTEND_DIR
from db import close_db
from routes import (auth, catalogos, catalogos_admin, citas, clientes,
                    notificaciones, reportes, usuarios, venta_paquete)


def create_app():
    app = Flask(__name__, static_folder=None)
    app.config.from_object(Config)
    app.teardown_appcontext(close_db)

    app.register_blueprint(auth.bp)
    app.register_blueprint(clientes.bp, url_prefix="/api/clientes")
    app.register_blueprint(catalogos.bp)
    app.register_blueprint(catalogos_admin.bp)
    app.register_blueprint(citas.bp)
    app.register_blueprint(venta_paquete.bp)
    app.register_blueprint(reportes.bp)
    app.register_blueprint(usuarios.bp)
    app.register_blueprint(notificaciones.bp)

    @app.after_request
    def cabeceras_seguridad(resp):
        resp.headers["X-Content-Type-Options"] = "nosniff"
        resp.headers["X-Frame-Options"] = "DENY"
        resp.headers["Referrer-Policy"] = "no-referrer"
        resp.headers["Content-Security-Policy"] = (
            "default-src 'self'; style-src 'self' 'unsafe-inline'; "
            "script-src 'self'; img-src 'self' data:; font-src 'self'; connect-src 'self';"
        )
        return resp

    @app.get("/api/health")
    def health():
        return jsonify(ok=True, mensaje="API funcionando")

    @app.route("/api/<path:resto>",
               methods=["GET", "POST", "PUT", "DELETE", "PATCH"])
    def api_no_encontrado(resto):
        return jsonify(error="Recurso de API no encontrado."), 404

    @app.get("/")
    def index():
        return send_from_directory(FRONTEND_DIR, "index.html")

    @app.get("/<path:filename>")
    def archivos_frontend(filename):
        return send_from_directory(FRONTEND_DIR, filename)

    @app.errorhandler(404)
    def no_encontrado(error):
        if request.path.startswith("/api/"):
            return jsonify(error="Recurso no encontrado."), 404
        return send_from_directory(FRONTEND_DIR, "pages/404.html"), 404

    @app.errorhandler(403)
    def sin_permiso(error):
        if request.path.startswith("/api/"):
            return jsonify(error="Acceso denegado."), 403
        return send_from_directory(FRONTEND_DIR, "pages/403.html"), 403

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=app.config["DEBUG"])