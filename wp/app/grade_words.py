"""The armor / shield proficiency in words with where it comes from (package 87A2 A1): "light armor (from "...")"."""
from wp.model import grades

OF_COMMAND = {"buy_armor_grade": grades.ARMOR, "buy_shield_grade": grades.SHIELD}


def text(tr, ch, what):
    said = tr("creation.%s.%s" % (grades.FIELD[what], grades.grade(ch, what)))
    giver = grades.giver(ch, what)
    return tr("grade.from", grade=said, name=giver) if giver else said


def of_command(tr, ch, command):
    """The words beside a purchase; "" = it is no proficiency."""
    return text(tr, ch, OF_COMMAND[command]) if command in OF_COMMAND else ""
