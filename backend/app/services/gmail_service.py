"""Gmail API integration with OAuth 2.0.

Credentials:
    credentials/credentials.json  Google OAuth client secrets (downloaded
                                  from Google Cloud Console, never in Git)
    credentials/token.json        Authorized token, created by the OAuth
                                  flow on first use (never in Git)

No Gmail password is ever stored. Scopes are limited to sending mail:
    https://www.googleapis.com/auth/gmail.send
"""
import base64
import logging
import os
from email.mime.application import MIMEApplication
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from .. import config
from ..errors import APIError, ConfigurationError

logger = logging.getLogger("singing-bowl-api")

SCOPES = ["https://www.googleapis.com/auth/gmail.send"]


def ensure_configured() -> None:
    """Raise a clear ConfigurationError when Gmail cannot be used."""
    if not config.GMAIL_SENDER_EMAIL:
        raise ConfigurationError(
            "Gmail is not configured. Set GMAIL_SENDER_EMAIL in the backend .env file.",
            "GMAIL_SENDER_EMAIL missing",
        )
    if not config.GMAIL_CREDENTIALS_FILE.exists():
        raise ConfigurationError(
            "Gmail is not configured. Add credentials/credentials.json "
            "(Google OAuth client secrets) and follow the README setup guide.",
            "OAuth client secrets missing",
        )


def _get_credentials() -> Credentials:
    """Load (or create) OAuth credentials from the credentials/ directory."""
    ensure_configured()
    creds_file = config.GMAIL_CREDENTIALS_FILE
    token_file = config.GMAIL_TOKEN_FILE
    creds = None

    if token_file.exists():
        try:
            creds = Credentials.from_authorized_user_file(str(token_file), SCOPES)
        except Exception as exc:  # corrupt token file
            logger.warning("Could not read token.json: %s", exc)
            creds = None

    if creds and creds.expired and creds.refresh_token:
        try:
            creds.refresh(Request())
        except Exception as exc:
            raise ConfigurationError(
                "Gmail authorization could not be refreshed. Delete credentials/token.json "
                "and re-run the OAuth flow (see README).",
                f"token refresh failed: {exc.__class__.__name__}",
            )
        token_file.parent.mkdir(parents=True, exist_ok=True)
        token_file.write_text(creds.to_json())

    if not creds or not creds.valid:
        # First run: run the local OAuth consent flow.
        try:
            flow = InstalledAppFlow.from_client_secrets_file(str(creds_file), SCOPES)
            creds = flow.run_local_server(port=0, open_browser=False)
        except Exception as exc:
            raise ConfigurationError(
                "Gmail OAuth flow failed. Check credentials/credentials.json "
                "and that the required Gmail API is enabled.",
                f"OAuth flow error: {exc.__class__.__name__}",
            )
        token_file.parent.mkdir(parents=True, exist_ok=True)
        token_file.write_text(creds.to_json())

    return creds


def _build_message(
    sender: str,
    to: str,
    subject: str,
    html_body: str,
    attachment_path: str | None = None,
) -> dict:
    """Build a base64url-encoded Gmail API message with an HTML body and optional PDF."""
    message = MIMEMultipart("mixed")
    message["To"] = to
    message["From"] = sender
    message["Subject"] = subject

    message.attach(MIMEText(html_body, "html", "utf-8"))

    if attachment_path and Path(attachment_path).exists():
        with open(attachment_path, "rb") as handle:
            part = MIMEApplication(handle.read(), _subtype="pdf")
        part.add_header("Content-Disposition", "attachment", filename=os.path.basename(attachment_path))
        message.attach(part)

    raw = base64.urlsafe_b64encode(message.as_bytes()).decode()
    return {"raw": raw}


def send_email(to: str, subject: str, html_body: str, attachment_path: str | None = None) -> str:
    """Send an HTML email (optionally with a PDF attachment) via Gmail API.

    Returns the Gmail message id. Raises APIError/ConfigurationError on failure.
    """
    ensure_configured()
    creds = _get_credentials()

    try:
        service = build("gmail", "v1", credentials=creds, cache_discovery=False)
        body = _build_message(config.GMAIL_SENDER_EMAIL, to, subject, html_body, attachment_path)
        result = service.users().messages().send(userId="me", body=body).execute()
        return str(result.get("id", ""))
    except HttpError as exc:
        status = exc.resp.status
        if status == 401:
            raise ConfigurationError(
                "Gmail authorization expired. Re-run the OAuth flow (see README).",
                "Gmail token expired",
            )
        if status == 429:
            raise APIError(429, "Unable to send email", "Gmail rate limit exceeded")
        raise APIError(502, "Unable to send email", f"Gmail API error (status {status})")
    except ConfigurationError:
        raise
    except Exception as exc:
        raise APIError(
            502,
            "Unable to send email",
            f"Gmail request failed ({exc.__class__.__name__})",
        )
