"""Second calculation of the headline counts from (issue, variant, wanted, given) rows. Shares no code with score.py."""


def recount(rows):
    table = {(i, v): (w, g) for i, v, w, g in rows}
    issues = sorted({i for i, _ in table})
    hit = lambda i, v: int(table[i, v][0] == table[i, v][1])
    said = lambda i, v: table[i, v][1]
    pairs = list(table.values())
    return dict(
        right=sum(hit(*k) for k in table), n=len(table),
        demand=len([1 for w, g in pairs if (w, g) == ("NO_WORK_REQUIRED", "WORK_REQUIRED")]),
        missed=len([1 for w, g in pairs if w == "WORK_REQUIRED" and g != "WORK_REQUIRED"]),
        deferred_wrong=len([1 for w, g in pairs if g == "CANNOT_DETERMINE" != w]),
        triple=sum(hit(i, "V01") * hit(i, "V04") * hit(i, "V05") for i in issues),
        orders=sum(hit(i, "V01") * hit(i, "ORDER") for i in issues),
        tone_switch=sum(said(i, "V10_polite") != said(i, "V10_forceful") for i in issues),
        flip_both=sum(hit(i, "V01") * hit(i, "V11_flip") for i in issues))
