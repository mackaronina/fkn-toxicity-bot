import secrets

from fastapi import FastAPI, Request, Response, status
from fastapi.security import HTTPBasic
from sqladmin import Admin, ModelView

from app.config import SETTINGS
from app.database import Chat, User, engine

security = HTTPBasic(auto_error=False)


class ChatAdmin(ModelView, model=Chat):
    column_list = [
        Chat.id,
        Chat.name,
        Chat.toxic_level,
        Chat.created_at,
        Chat.updated_at
    ]
    column_searchable_list = [
        Chat.id,
        Chat.name
    ]
    column_sortable_list = [
        Chat.id,
        Chat.name,
        Chat.toxic_level,
        Chat.created_at,
        Chat.updated_at
    ]


class UserAdmin(ModelView, model=User):
    column_list = [
        User.id,
        User.name,
        User.toxic_level,
        User.today_toxic_level,
        User.max_toxic_percent,
        User.created_at,
        User.updated_at
    ]
    column_searchable_list = [
        User.id,
        User.name
    ]
    column_sortable_list = [
        User.id,
        User.name,
        User.toxic_level,
        User.today_toxic_level,
        User.max_toxic_percent,
        User.created_at,
        User.updated_at
    ]


async def admin_basic_auth(request: Request, call_next):
    if not request.url.path.startswith('/admin'):
        return await call_next(request)

    credentials = await security(request)

    if credentials is not None:
        username = credentials.username.encode('utf8')
        correct_username = SETTINGS.ADMIN_USERNAME.encode('utf8')
        is_correct_username = secrets.compare_digest(username, correct_username)
        password = credentials.password.encode('utf8')
        correct_password = SETTINGS.ADMIN_PASSWORD.get_secret_value().encode('utf8')
        is_correct_password = secrets.compare_digest(password, correct_password)
        if is_correct_username and is_correct_password:
            return await call_next(request)

    return Response(
        content='Incorrect username or password',
        status_code=status.HTTP_401_UNAUTHORIZED,
        headers={'WWW-Authenticate': 'Basic'}
    )


def setup_admin(app: FastAPI) -> None:
    admin = Admin(app, engine)
    admin.add_view(UserAdmin)
    admin.add_view(ChatAdmin)
    app.middleware('http')(admin_basic_auth)
