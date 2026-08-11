"""CSV export built with pandas."""
from io import StringIO

import pandas as pd

CSV_COLUMNS = [
    "business",
    "owner",
    "email",
    "phone",
    "country",
    "source",
    "score",
    "contacted",
    "email_sent",
    "email_failed",
]

EXPORT_FILENAME = "singing-bowl-leads.csv"


def leads_to_csv(leads) -> str:
    """Serialize ORM lead objects to a CSV string."""
    rows = [
        {
            "business": lead.business_name or "",
            "owner": lead.owner_name or "",
            "email": lead.email or "",
            "phone": lead.phone or "",
            "country": lead.country or "",
            "source": lead.source or "",
            "score": lead.score or 0,
            "contacted": "Yes" if lead.contacted else "No",
            "email_sent": "Yes" if lead.email_sent else "No",
            "email_failed": "Yes" if lead.email_failed else "No",
        }
        for lead in leads
    ]
    frame = pd.DataFrame(rows, columns=CSV_COLUMNS)
    buffer = StringIO()
    frame.to_csv(buffer, index=False)
    return buffer.getvalue()
