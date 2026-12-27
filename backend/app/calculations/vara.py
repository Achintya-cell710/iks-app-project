"""Traditional weekday (Vara) assignment for a sunrise-based Panchang day."""
from dataclasses import dataclass
from datetime import date
from zoneinfo import ZoneInfo

# Sunday=1 through Saturday=7, matching common Panchang indexing.
VARA_NAMES=("Ravivara","Somavara","Mangalavara","Budhavara","Guruvara","Shukravara","Shanivara")

@dataclass(frozen=True,slots=True)
class VaraAssignment:
    local_date: date
    index: int
    name: str

def vara_at_sunrise(local_date: date, timezone_name: str) -> VaraAssignment:
    """Vara is the weekday of the local date on which sunrise occurs."""
    ZoneInfo(timezone_name)  # validate IANA zone rather than silently accepting typos
    index=((local_date.weekday()+1)%7)+1
    return VaraAssignment(local_date,index,VARA_NAMES[index-1])
