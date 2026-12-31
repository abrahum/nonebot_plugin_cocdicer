"""Regression tests for Investigator Pydantic v2 initialization (issue #13)."""

import importlib.util
from pathlib import Path

from pydantic import BaseModel


def _load_investigator_class():
    # Load investigator.py directly without triggering nonebot driver/localstore init
    path = Path(__file__).resolve().parent.parent / "nonebot_plugin_cocdicer" / "investigator.py"
    spec = importlib.util.spec_from_file_location("cocdicer_investigator", path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.Investigator


Investigator = _load_investigator_class()


def test_investigator_default_init_works_on_pydantic_v2():
    inv = Investigator()
    assert inv.name == "佚名调查员"
    assert inv.age == 20
    assert inv.san == inv.pow
    assert inv.skills == {}
    assert "佚名调查员" in inv.output()
    msg = inv.age_change(25)
    assert "教育增强判定" in msg


def test_investigator_roundtrip_with_aliases_and_explicit_san():
    class Wrapper(BaseModel):
        data: dict[str, Investigator]

    inv = Investigator(name="测试调查员", age=30, **{"str": 60, "int": 70}, con=55, siz=65, dex=50, app=45, pow=60, edu=75, luc=50, san=42)
    assert inv.str_field == 60
    assert inv.int_field == 70
    assert inv.san == 42

    dumped = Wrapper(data={"u1": inv}).model_dump_json(by_alias=True)
    loaded = Wrapper.model_validate_json(dumped)
    assert loaded.data["u1"].str_field == 60
    assert loaded.data["u1"].int_field == 70
    assert loaded.data["u1"].san == 42
    assert loaded.data["u1"].name == "测试调查员"


def test_investigator_skills_not_shared_between_instances():
    inv1 = Investigator()
    inv2 = Investigator()
    inv1.skills["侦查"] = 70
    assert "侦查" not in inv2.skills
