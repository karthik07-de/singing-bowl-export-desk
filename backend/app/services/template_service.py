"""Email template personalization.

Supported variables:
    {{ownerName}}      -> lead owner name (fallback: greeting without a name)
    {{businessName}}   -> lead business name
    {{whatsappNumber}} -> application configuration (WHATSAPP_NUMBER)
    {{unsubscribeUrl}} -> application configuration (UNSUBSCRIBE_URL)
"""
import re

DEFAULT_SUBJECT = "Handcrafted Singing Bowl Export Catalog"
DEFAULT_TEMPLATE = """<p>Hello {{ownerName}},</p>

<p>We export handcrafted singing bowls and Tibetan wellness items for {{businessName}}.</p>

<p>I have attached our product catalog PDF for your review.</p>

<p>WhatsApp: {{whatsappNumber}}</p>

<p><a href="{{unsubscribeUrl}}">Unsubscribe</a></p>"""


def personalize(template: str, lead, config) -> str:
    """Replace template variables with real values for a single lead.

    When the owner name is unavailable the greeting becomes "Hello,"
    instead of "Hello None,".
    """
    owner = (getattr(lead, "owner_name", None) or "").strip()
    business = (getattr(lead, "business_name", None) or "").strip()

    html = template or DEFAULT_TEMPLATE

    # Owner-specific greeting handling.
    if owner:
        html = re.sub(
            r"Hello\s*\{\{\s*ownerName\s*\}\}", f"Hello {owner}", html, flags=re.IGNORECASE
        )
    else:
        html = re.sub(r"Hello\s*\{\{\s*ownerName\s*\}\}", "Hello", html, flags=re.IGNORECASE)

    replacements = {
        r"\{\{\s*ownerName\s*\}\}": owner,
        r"\{\{\s*businessName\s*\}\}": business,
        r"\{\{\s*whatsappNumber\s*\}\}": getattr(config, "WHATSAPP_NUMBER", "") or "",
        r"\{\{\s*unsubscribeUrl\s*\}\}": getattr(config, "UNSUBSCRIBE_URL", "") or "#",
    }
    for pattern, value in replacements.items():
        html = re.sub(pattern, value, html)
    return html
