"""
Module implementating the sending (by email) of new user credentials
"""
from ecodev_core import send_email

from app.constants import APP_NAME
from ecodev_core import AppUser


def send_credentials(email: str, user: AppUser, password: str) -> None:
    """
    Send email with credentials to provided email address.
    """

    body = f"""
    <body><p>
    You have received new credentials for {APP_NAME}!
    <br>
    <br>
    Your username: {user.user}<br>
    Your password: {password}<br>
    <br>
    <br>
    Thanks & Kind regards,<br>
    IT team<br>
    </p></body>"""
    send_email(email, body, f'{APP_NAME} Credentials')
