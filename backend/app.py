from flask import Flask, request, jsonify, render_template, redirect, url_for, session
from flask_graphql import GraphQLView
from graphql_schema import schema
from auth import requires_auth, verify_jwt
from models import init_db
from dotenv import load_dotenv
import os

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET", "devsecret")

# initialize DB
init_db()

# GraphQL endpoint protected with Keycloak
@app.route("/graphql", methods=["GET", "POST"])
@requires_auth
def graphql_view():
    # flask_graphql's GraphQLView class isn't designed to be used via decorator easily,
    # so we will call the schema directly for simplicity.
    data = request.get_json()
    result = schema.execute(
        data.get("query"),
        variables=data.get("variables"),
        context_value=request,  # resolvers can use flask.g
    )
    out = {}
    if result.errors:
        out["errors"] = [str(e) for e in result.errors]
    if result.data:
        out["data"] = result.data
    return jsonify(out)

# Simple pages for demo UI (this is not a full SPA)
@app.route("/")
def index():
    return render_template("index.html", keycloak_base=os.getenv("KEYCLOAK_BASE", "http://localhost:8080"),
                           realm=os.getenv("KEYCLOAK_REALM", "todo-realm"),
                           client_id=os.getenv("KEYCLOAK_CLIENT_ID", "todo-client"),
                           redirect_uri=os.getenv("REDIRECT_URI", "http://localhost:5000/callback"))

@app.route("/callback")
def callback():
    # For demo: we expect front-end to get token using Keycloak and then store it in JS.
    return "Callback page. In production implement OAuth2/OIDC code flow or implicit flow."

if __name__ == "__main__":
    app.run(debug=True)
