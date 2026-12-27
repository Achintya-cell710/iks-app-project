from datetime import date
import pytest
from app.calculations.vara import vara_at_sunrise

@pytest.mark.parametrize("day,index,name",[
(date(2027,1,1),6,"Shukravara"),
(date(2027,1,2),7,"Shanivara"),
(date(2027,1,3),1,"Ravivara"),
(date(2027,1,4),2,"Somavara"),
])
def test_vara_follows_local_sunrise_date(day,index,name):
    result=vara_at_sunrise(day,"Asia/Kolkata")
    assert (result.index,result.name)==(index,name)

def test_invalid_timezone_rejected():
    with pytest.raises(Exception):
        vara_at_sunrise(date(2027,1,1),"Not/A_Zone")
