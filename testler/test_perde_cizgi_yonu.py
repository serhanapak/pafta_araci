"""A wall's drawing direction is not evidence about its physical type."""
import math

import ezdxf
import pytest

from pafta.perde_etiket import perde_katmani_onerisi


def _walls(kind, angle=0, offset=(0, 0), *, width=30, length=300, other_layer=False):
    doc = ezdxf.new("R2010")
    doc.header["$INSUNITS"] = 5
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))

    def point(x, y):
        return c*x-s*y+offset[0], s*x+c*y+offset[1]

    msp = doc.modelspace()
    for n in range(6):
        x, y = n*500, 0
        if kind == "closed":
            msp.add_lwpolyline([point(x,y), point(x+length,y), point(x+length,y+width), point(x,y+width)],
                               close=True, dxfattribs={"layer": "Panel"})
        else:
            for i, dy in enumerate((0, width)):
                a, b = point(x,y+dy), point(x+length,y+dy)
                if kind == "opposite" and i == 1 or kind == "reverse_both":
                    a, b = b, a
                msp.add_line(a,b,dxfattribs={"layer": "Other" if other_layer and i else "Panel"})
        msp.add_text(f"PB{n+1} (30/300)", dxfattribs={"height":10,"insert":point(x+50,y+40),"rotation":angle})
    return doc


@pytest.mark.parametrize("kind", ["same", "opposite", "reverse_both", "closed"])
@pytest.mark.parametrize("angle", [0, 21, 90, -137])
@pytest.mark.parametrize("offset", [(0,0), (1000000,-2000000)])
def test_wall_vote_is_invariant_to_vertex_order_rotation_and_translation(kind, angle, offset):
    doc = _walls(kind,angle,offset)
    result = perde_katmani_onerisi(doc,1.0)
    assert result.durum == "ONERI"
    assert result.katman == "Panel" and result.oy == result.etiket_adedi == 6


@pytest.mark.parametrize("kwargs", [{"width":32},{"length":350},{"other_layer":True}])
def test_direction_fix_does_not_relax_dimensions_or_layer_evidence(kwargs):
    assert perde_katmani_onerisi(_walls("opposite",**kwargs),1.0).durum == "YETERSIZ"
