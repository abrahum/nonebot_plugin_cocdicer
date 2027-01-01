import sys
from importlib import import_module
from pathlib import Path
from types import ModuleType
from unittest.mock import patch


# Load the command logic without starting the NoneBot driver or local store.
package = ModuleType("cocdicer_test")
package.__path__ = [str(Path(__file__).resolve().parents[1] / "nonebot_plugin_cocdicer")]
with patch.dict(sys.modules, {package.__name__: package}):
    dices = import_module("cocdicer_test.dices")


def test_check_example_uses_dice_expression_and_separate_target():
    help_text = dices.help_message("r")
    assert ".rd 70" in help_text
    assert "a：检定" not in help_text
    assert dices.rd0("a 70") == help_text
    with patch.object(dices, "expr", return_value="result") as roll:
        assert dices.rd0("d 70") == "result"
        die, target = roll.call_args.args
        assert str(die) == "D100"
        assert target == 70


def test_repeat_example():
    assert ".rd#2 70" in dices.help_message("r")
    with patch.object(dices, "expr", return_value="result"):
        assert dices.rd0("d#2 70") == "result\nresult"


def test_main_help_and_plain_roll():
    assert ".rd 70" in dices.help_message("")
    assert ".r1d100" in dices.help_message("r")
    assert dices.rd0("1d100").startswith("D100=")


def test_bonus_penalty_and_arithmetic_examples():
    for args in ("db 70", "dp 70", "2d6+3"):
        assert ".r" + args in dices.help_message("r")
        assert dices.rd0(args) != dices.help_message("r")
