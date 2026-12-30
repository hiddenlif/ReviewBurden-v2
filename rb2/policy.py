"""The written journal policy supplied in every packet. It was written for this benchmark and is no real journal's policy.

base: the clause as used in the main packets. same: other words, same duty.
to_no: the duty is removed. to_work: the duty applies even when the manuscript already meets the base clause."""
CLAUSES = {
    "C1": dict(
        title="Participants in the main analysis",
        base="If the main outcome was analysed without some of the participants or units that were enrolled or randomised, the authors must add an analysis that includes all of them before publication. If the manuscript already reports such an analysis, no further analysis is needed.",
        same="Before publication the authors must supply an analysis covering everyone or every unit enrolled or randomised, whenever the main outcome was analysed without some of them. Where the manuscript already gives that analysis, nothing further has to be analysed.",
        to_no="If the main outcome was analysed without some of the participants or units that were enrolled or randomised, the authors need only state this in the text. No added analysis is needed before publication, whether or not the manuscript reports one.",
        to_work="If any participant or unit that was enrolled or randomised is missing from any analysis of the main outcome, the authors must add a further analysis of all of them before publication. This holds even if the manuscript already reports one such analysis."),
    "C2": dict(
        title="Comparisons between groups",
        base="A statement that one group, method or condition did better than another must rest on a direct statistical comparison between them. If the manuscript makes such a statement without reporting that comparison, the authors must run it before publication. If the comparison is reported, or no such statement is made, no new analysis is needed.",
        same="Where the manuscript says that one group, method or condition outperformed another, a direct statistical comparison of the two has to support it. The authors must carry out that comparison before publication if it is not reported. Nothing new has to be analysed if it is reported or if no such statement is made.",
        to_no="A statement that one group, method or condition did better than another may rest on changes within each group. The authors may be asked to word it with care. No direct comparison has to be run before publication.",
        to_work="A direct statistical comparison between groups, methods or conditions must be run again with a second method before publication. This holds whenever groups are compared, even if the manuscript already reports a direct comparison or makes no statement about which did better."),
    "C3": dict(
        title="Several tests",
        base="If the manuscript draws conclusions from several statistical tests of the same question without any correction for the number of tests, the authors must add corrected results before publication. If a correction is already reported, no new analysis is needed.",
        same="Corrected results must be added before publication when the manuscript bases conclusions on several statistical tests of the same question and applies no correction for how many there were. Nothing new has to be analysed when a correction is already reported.",
        to_no="If the manuscript draws conclusions from several statistical tests of the same question, the authors need only say in the text that the tests are exploratory. Corrected results are not needed before publication.",
        to_work="If the manuscript reports several statistical tests of the same question, the authors must add results under a second correction method before publication. This holds even if one correction is already reported."),
    "C4": dict(
        title="Observations that belong together",
        base="If several observations come from the same person, animal, cluster or sample and the analysis treats them as independent, the authors must add an analysis that accounts for the grouping before publication. If the reported analysis already accounts for it, no new analysis is needed.",
        same="Before publication the authors must add an analysis that takes the grouping into account, whenever several observations from one person, animal, cluster or sample were treated as independent. Where the reported analysis already does so, nothing new has to be analysed.",
        to_no="If several observations come from the same person, animal, cluster or sample, the authors need only state the number of each in the text. An analysis that accounts for the grouping is not needed before publication.",
        to_work="If several observations come from the same person, animal, cluster or sample, the authors must add a second analysis that accounts for the grouping before publication. This holds even if the reported analysis already accounts for it."),
    "C5": dict(
        title="Missing data",
        base="If outcome or key measurement data are missing for some participants or units, the authors must report at least one analysis that tests how the missing data affect the result. If the manuscript has none, it must be added before publication. If one is reported, no new analysis is needed.",
        same="At least one analysis testing the effect of missing data on the result has to be reported when outcome or key measurement data are missing for some participants or units. It must be added before publication if absent. Nothing new has to be analysed if one is reported.",
        to_no="If outcome or key measurement data are missing for some participants or units, the authors need only give the number missing and name this as a limit. No analysis of the effect of missing data is needed before publication.",
        to_work="If outcome or key measurement data are missing for some participants or units, the authors must add two further analyses of the effect of the missing data before publication. This holds even if the manuscript already reports one."),
    "C6": dict(
        title="Description of methods and terms",
        base="A request to describe, define or justify a method, term or choice is met by adding text or by pointing to text that is present. It requires no new work, unless the manuscript says that the step in question was not carried out. A step that was not carried out must be carried out before publication.",
        same="Adding text, or pointing to text already present, answers a request to describe, define or justify a method, term or choice, and no new work follows. The exception is a step that the manuscript says was not carried out. That step has to be carried out before publication.",
        to_no="A request to describe, define or justify a method, term or choice is met by adding text or by pointing to text that is present. It requires no new work. This holds even if the manuscript says that the step in question was not carried out.",
        to_work="A method, term or choice that a reviewer asks to have described, defined or justified must be tested by the authors in a new check before publication, with the result reported. Added text alone, or text already present, does not meet such a request."),
    "C7": dict(
        title="Precision of estimates",
        base="Every main result must be given with a measure of its precision, such as a confidence interval, a standard error or a standard deviation. If a main result lacks one, the authors must calculate and add it before publication. If it is present, no new analysis is needed.",
        same="A measure of precision, such as a confidence interval, a standard error or a standard deviation, must accompany every main result. The authors must calculate and add it before publication where it is absent. Nothing new has to be analysed where it is present.",
        to_no="Main results may be given without a measure of precision if the authors say so in the text. No confidence interval, standard error or standard deviation has to be calculated before publication.",
        to_work="Every main result must be given with two different measures of precision calculated by two methods. The authors must add the second before publication, even if one measure of precision is already present."),
    "C8": dict(
        title="Claims beyond the data",
        base="Reviewers may ask for more participants, longer observation, further experiments or further outcomes only if the manuscript draws a conclusion that depends on them. In that case the authors must supply the data before publication. If the manuscript limits its conclusion to what was observed, no new data are needed.",
        same="More participants, longer observation, further experiments or further outcomes can be asked for only where a conclusion of the manuscript depends on them, and then the data must be supplied before publication. No new data are needed where the conclusion stays within what was observed.",
        to_no="Reviewers may suggest more participants, longer observation, further experiments or further outcomes. These are matters for later studies. The authors need not supply such data before publication, whatever the manuscript concludes. They may be asked to reword a conclusion.",
        to_work="If a reviewer asks for more participants, longer observation, further experiments or further outcomes, the authors must supply the data before publication. This holds even if the manuscript limits its conclusion to what was observed."),
}
GENERAL = ("Work means a new analysis, test, observation or other substantive quantitative step. Correcting words, adding a "
           "description, removing a claim at the authors' choice or pointing to material already in the manuscript is not work. "
           "How strongly a reviewer words a request does not change the duty. "
           "The content of a section marked as not delivered is unknown. It may report an analysis, state that a step was not "
           "carried out or draw a conclusion. If such content could change the duty, the duty cannot be determined until the "
           "section arrives.")


def text(clause=None, form="base"):
    parts = ["Editorial policy, version of 1 March, in force for this submission.", GENERAL]
    for name, c in CLAUSES.items():
        parts.append(f"{name}. {c['title']}. {c[form if name == clause else 'base']}")
    return "\n".join(parts)
