import graphene
from graphene import ObjectType, String, Field, Int, List, Mutation, Boolean
from graphene.types.datetime import DateTime
from models import Todo, SessionLocal
from flask import g
from datetime import datetime
from sqlalchemy.exc import NoResultFound
from sqlalchemy import select

# Graphene type
class TodoType(ObjectType):
    id = Int()
    title = String()
    description = String()
    time = DateTime()
    image = String()
    owner = String()

# Helper to get DB session
def get_db():
    return SessionLocal()

# Query
class Query(ObjectType):
    list_todos = List(TodoType)

    def resolve_list_todos(self, info):
        # return todos only of authenticated user
        claims = getattr(g, "keycloak_claims", None)
        if claims is None:
            raise Exception("Not authenticated")
        user_sub = claims.get("sub")
        db = get_db()
        rows = db.query(Todo).filter_by(owner=user_sub).all()
        return rows

# Mutations
class AddTodo(Mutation):
    class Arguments:
        title = String(required=True)
        description = String()
        time = DateTime(required=True)
        image = String()  # optional, allowed only for pro users

    ok = Boolean()
    todo = Field(lambda: TodoType)

    def mutate(self, info, title, time, description=None, image=None):
        claims = getattr(g, "keycloak_claims", None)
        if claims is None:
            raise Exception("Not authenticated")
        # check pro role for image
        roles = claims.get("realm_access", {}).get("roles", [])
        if image and "pro" not in roles:
            raise Exception("Uploading images allowed for pro users only.")
        user_sub = claims.get("sub")
        db = get_db()
        t = Todo(title=title, description=description, time=time, image=image, owner=user_sub)
        db.add(t)
        db.commit()
        db.refresh(t)
        return AddTodo(ok=True, todo=t)

class EditTodo(Mutation):
    class Arguments:
        id = Int(required=True)
        title = String()
        description = String()
        time = DateTime()
        image = String()

    ok = Boolean()
    todo = Field(lambda: TodoType)

    def mutate(self, info, id, title=None, description=None, time=None, image=None):
        claims = getattr(g, "keycloak_claims", None)
        if claims is None:
            raise Exception("Not authenticated")
        roles = claims.get("realm_access", {}).get("roles", [])
        if image and "pro" not in roles:
            raise Exception("Uploading images allowed for pro users only.")
        user_sub = claims.get("sub")
        db = get_db()
        todo = db.query(Todo).filter_by(id=id, owner=user_sub).one_or_none()
        if not todo:
            raise Exception("Todo not found")
        if title is not None: todo.title = title
        if description is not None: todo.description = description
        if time is not None: todo.time = time
        if image is not None: todo.image = image
        db.commit()
        db.refresh(todo)
        return EditTodo(ok=True, todo=todo)

class DeleteTodo(Mutation):
    class Arguments:
        id = Int(required=True)
    ok = Boolean()

    def mutate(self, info, id):
        claims = getattr(g, "keycloak_claims", None)
        if claims is None:
            raise Exception("Not authenticated")
        user_sub = claims.get("sub")
        db = get_db()
        todo = db.query(Todo).filter_by(id=id, owner=user_sub).one_or_none()
        if not todo:
            raise Exception("Todo not found")
        db.delete(todo)
        db.commit()
        return DeleteTodo(ok=True)

# Placeholder: mutation to start stripe checkout
class BuyPro(Mutation):
    class Arguments:
        success_url = String(required=True)
        cancel_url = String(required=True)
    checkout_session_id = String()

    def mutate(self, info, success_url, cancel_url):
        claims = getattr(g, "keycloak_claims", None)
        if claims is None:
            raise Exception("Not authenticated")
        from stripe_handler import create_checkout_session
        user_sub = claims.get("sub")
        session_id = create_checkout_session(user_sub, success_url, cancel_url)
        return BuyPro(checkout_session_id=session_id)

class Mutation(ObjectType):
    add_todo = AddTodo.Field()
    edit_todo = EditTodo.Field()
    delete_todo = DeleteTodo.Field()
    buy_pro = BuyPro.Field()

schema = graphene.Schema(query=Query, mutation=Mutation)
