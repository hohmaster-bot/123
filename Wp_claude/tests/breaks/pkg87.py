"""Break registry: package 87A (the rows of the downtime, the course per exchange, old settings; attack and damage as two
throws, the movement, the wheel of the attacks)."""
D = ("ui/test_p87d.py",)

ENTRIES = [
    dict(id="p87-course-common", file="wp/model/attention.py", old="    return ch.attention_course + own(ch, exchange)",
         new="    return ch.attention_course + sum(ch.attention_courses.values())", suites=D,
         rule="R: a course helps only its own exchange"),
    dict(id="p87-course-old-lost", file="wp/model/attention.py", old="    return ch.attention_course + own(ch, exchange)",
         new="    return own(ch, exchange)", suites=D, rule="R: courses bought before go on counting for every exchange"),
    dict(id="p87-downtime-cut", file="wp/ui/action_rows.py", old="        line = FlowLayout(holder)\n",
         new="        from PySide6.QtWidgets import QHBoxLayout\n        line = QHBoxLayout(holder)\n", suites=D,
         rule="R: every button of the downtime is inside the visible part at every width"),
    dict(id="p87-old-settings", file="wp/settings/store.py", old="    return FrozenDict(dict(gone, **{k: v for k, v in prof.items() if v is not None})) if gone else prof",
         new="    return prof", suites=("ui/test_p87r.py",),
         rule="R: a field missing in old settings gets its default in one place"),
]
