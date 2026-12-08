const fs = require("fs");
const {Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, ImageRun, HeadingLevel,
  AlignmentType, WidthType, ShadingType, BorderStyle, LevelFormat, Footer, PageNumber, PageBreak} = require("docx");

const W = 9360; // content width, US Letter 1" margins
const F = "Arial";
const styles = {
  default: {document: {run: {font: F, size: 21}}},
  paragraphStyles: [
    {id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
      run: {size: 30, bold: true, font: F, color: "1F3A5F"}, paragraph: {spacing: {before: 320, after: 140}, outlineLevel: 0}},
    {id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true,
      run: {size: 24, bold: true, font: F, color: "2A78D6"}, paragraph: {spacing: {before: 220, after: 100}, outlineLevel: 1}},
  ]};
const numbering = {config: [{reference: "b", levels: [{level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT,
  style: {paragraph: {indent: {left: 540, hanging: 270}}}}]},
  {reference: "n1", levels: [{level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT,
  style: {paragraph: {indent: {left: 540, hanging: 360}}}}]},
  {reference: "n2", levels: [{level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT, style: {paragraph: {indent: {left: 540, hanging: 360}}}}]},
  {reference: "n3", levels: [{level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT, style: {paragraph: {indent: {left: 540, hanging: 360}}}}]}]};

const runs = (t, o = {}) => {
  // **bold** inline markup
  return t.split(/(\*\*[^*]+\*\*)/).filter(Boolean).map(s =>
    s.startsWith("**") ? new TextRun({text: s.slice(2, -2), bold: true, font: F, ...o}) : new TextRun({text: s, font: F, ...o}));
};
const P = (t, o = {}) => new Paragraph({children: runs(t), spacing: {after: 120, line: 276}, ...o});
const H1 = t => new Paragraph({heading: HeadingLevel.HEADING_1, children: [new TextRun({text: t, font: F})]});
const H2 = t => new Paragraph({heading: HeadingLevel.HEADING_2, children: [new TextRun({text: t, font: F})]});
const B = t => new Paragraph({numbering: {reference: "b", level: 0}, children: runs(t), spacing: {after: 70, line: 264}});
const N = (t, ref = "n1") => new Paragraph({numbering: {reference: ref, level: 0}, children: runs(t), spacing: {after: 80, line: 264}});
const cap = t => new Paragraph({alignment: AlignmentType.CENTER, spacing: {after: 200},
  children: [new TextRun({text: t, italics: true, size: 18, color: "52514E", font: F})]});
const img = (name, wIn, ratio) => new Paragraph({alignment: AlignmentType.CENTER, spacing: {before: 100, after: 40},
  children: [new ImageRun({type: "png", data: fs.readFileSync(`figures/${name}.png`),
    transformation: {width: Math.round(wIn * 96), height: Math.round(wIn * 96 * ratio)},
    altText: {title: name, description: name, name}})]});
const fig = (name, wIn, ratio, caption) => [img(name, wIn, ratio), cap(caption)];

const bd = {style: BorderStyle.SINGLE, size: 4, color: "D0D0CC"};
const borders = {top: bd, bottom: bd, left: bd, right: bd};
function table(head, rows, widths, opts = {}) {
  const cell = (t, w, hdr, i) => new TableCell({width: {size: w, type: WidthType.DXA}, borders,
    shading: hdr ? {fill: "1F3A5F", type: ShadingType.CLEAR, color: "auto"} : (opts.zebra && rows.indexOf(t) >= 0 ? undefined : undefined),
    margins: {top: 60, bottom: 60, left: 100, right: 100},
    children: [new Paragraph({alignment: i === 0 ? AlignmentType.LEFT : (opts.left ? AlignmentType.LEFT : AlignmentType.CENTER),
      children: [new TextRun({text: String(t), font: F, size: 18, bold: hdr, color: hdr ? "FFFFFF" : "0B0B0B"})]})]});
  return new Table({width: {size: widths.reduce((a, b) => a + b), type: WidthType.DXA}, columnWidths: widths,
    rows: [new TableRow({tableHeader: true, children: head.map((h, i) => cell(h, widths[i], true, i))}),
      ...rows.map(r => new TableRow({children: r.map((c, i) => cell(c, widths[i], false, i))}))]});
}
const gap = () => new Paragraph({spacing: {after: 120}, children: []});
const footer = txt => new Footer({children: [new Paragraph({alignment: AlignmentType.CENTER, children: [
  new TextRun({text: txt + "  |  Page ", size: 16, color: "8A8983", font: F}),
  new TextRun({children: [PageNumber.CURRENT], size: 16, color: "8A8983", font: F})]})]});
const page = {size: {width: 12240, height: 15840}, margin: {top: 1440, right: 1440, bottom: 1300, left: 1440}};

// =============================================================== RESEARCH PAPER
const paper = [
  new Paragraph({spacing: {before: 600, after: 120}, children: [new TextRun({text: "Employee Engagement, Satisfaction and Burnout Diagnostic Analysis", bold: true, size: 40, font: F, color: "1F3A5F"})]}),
  new Paragraph({spacing: {after: 240}, children: [new TextRun({text: "Palo Alto Networks: early-warning analytics for HR", size: 26, font: F, color: "2A78D6"})]}),
  new Paragraph({border: {bottom: {style: BorderStyle.SINGLE, size: 8, color: "2A78D6", space: 4}}, spacing: {after: 200}, children: []}),
  H1("Abstract"),
  P("This study builds an early-warning diagnostic for employee experience at Palo Alto Networks using survey and HR records for 1,470 employees. We construct five KPIs: an Engagement Index, a Burnout Risk Score, a Work-Life Balance Index, a Satisfaction Stability Score and a Workload Stress Indicator. We then test how they vary with workload, career stage and attrition."),
  P("Four findings stand out. First, **overtime is the sharpest warning signal**: overtime staff are 28% of the workforce but 54% of leavers, and they leave at three times the rate of colleagues (30.5% vs 10.4%). Second, **low engagement predicts exit**: employees who left scored 8.4 points lower on the Engagement Index (50.4 vs 58.8, p < 0.001), and the bottom engagement quartile has 2.5 times the attrition of the top. Third, **the two signals compound**: low-engagement employees who also work overtime have a 46% attrition rate. Fourth, **engagement itself is flat across roles, levels, tenure, travel and commute**, so it cannot be predicted from HR records alone and has to be measured directly. We close with targeted, evidence-based recommendations and a live Streamlit dashboard for managers."),

  H1("1. Introduction"),
  P("In a high-performance cybersecurity organisation, burnout often precedes attrition, declining engagement erodes productivity and innovation, and poor work-life balance raises long-term turnover risk. Most turnover analysis is retrospective: it explains why people left. HR currently lacks a unified engagement health index, clear visibility into burnout-prone groups, and an understanding of how overtime, work-life balance and satisfaction interact. As a result, interventions tend to be late-stage and reactive."),
  P("This project shifts the analysis earlier. It treats engagement and well-being as the primary signals and uses attrition only as context to check whether those signals carry information about future exits."),
  P("**Research questions**"),
  N("How engaged is the workforce overall, and how are satisfaction ratings distributed?"),
  N("Which employee groups are most exposed to burnout risk?"),
  N("How do overtime, business travel and commute distance relate to engagement and work-life balance?"),
  N("Does engagement vary by job role, level or career stage, and is stagnation linked to disengagement?"),
  N("Do employees who left differ in engagement from those who stayed?"),

  H1("2. Data and validation"),
  P("The dataset contains 1,470 employee records with 31 fields covering demographics, compensation, role, tenure, workload (overtime, travel, commute) and five ordinal survey ratings on a 1 to 4 scale (job involvement, job satisfaction, environment satisfaction, relationship satisfaction, work-life balance). 237 employees (16.1%) have left."),
  P("**Validation results.** There are no missing values and no duplicate rows. Every one of the five ordinal ratings falls within the valid 1 to 4 range. The analysis pipeline nevertheless treats out-of-range values as missing and imputes the column median, so it remains safe if new data is loaded. Ratings were rescaled from 1 to 4 onto a 0 to 100 range so that different dimensions are directly comparable."),

  H1("3. Methodology"),
  H2("3.1 Key performance indicators"),
  table(["KPI", "Definition", "Range"], [
    ["Engagement Index", "Mean of four items (Job Involvement, Job Satisfaction, Environment Satisfaction, Relationship Satisfaction), each rescaled to 0-100 with equal weights. A standardised z-score version is also stored.", "0-100"],
    ["Burnout Risk Score", "OverTime = Yes (1 point) + Work-Life Balance <= 2 (1 point). Level: 0 = Low, 1 = Medium, 2 = High.", "0-2"],
    ["Work-Life Balance Index", "Work-Life Balance rating rescaled to 0-100 and averaged.", "0-100"],
    ["Satisfaction Stability", "100 x (1 - SD of the three satisfaction ratings / maximum possible SD). 100 means equally satisfied on every dimension.", "0-100"],
    ["Workload Stress", "(Travel score + 2 x Overtime) / 4 x 100, where Travel = 0 (none), 1 (rarely), 2 (frequently). Overtime is weighted double.", "0-100"],
  ], [2000, 6560, 800], {left: true}),
  gap(),
  H2("3.2 Segments"),
  P("Commute bands are short (5 km or less), medium (6 to 15 km) and long (over 15 km). Tenure bands follow years at the company. An employee is flagged as **stagnant** with 4 or more years since the last promotion and 4 or more years in the current role (285 employees, 19.4%)."),
  H2("3.3 Statistical approach"),
  P("Group differences are tested with Welch's t-test (two groups) and one-way ANOVA (three or more groups). Relationships with continuous career variables use Pearson correlation. We report effect sizes alongside p-values, and treat p < 0.05 as significant. Attrition is used only as context and is never an input to the engagement or burnout indices."),

  H1("4. Findings"),
  H2("4.1 Organisation-wide engagement"),
  P("The average Engagement Index is **57.4 out of 100** (median 58.3, SD 16.8). About a third of employees (498, 33.9%) score below 50. The Work-Life Balance Index averages 58.7, which corresponds to a 2.76 average rating on the 1 to 4 scale. Satisfaction Stability averages 43.2, meaning that many employees are satisfied on some dimensions and dissatisfied on others rather than uniformly content or uniformly unhappy."),
  ...fig("fig1_distribution", 5.6, 3.3 / 6.2, "Figure 1. Distribution of the Engagement Index (n = 1,470)."),
  P("Ratings differ in shape by dimension. Job involvement and work-life balance cluster in the middle (59% and 61% rate 3). The three satisfaction dimensions are split, with roughly 19 to 20% rating 1 and 29 to 31% rating 4. About 39% of employees rate job satisfaction 1 or 2."),
  ...fig("fig2_ratings", 5.8, 3.4 / 6.4, "Figure 2. Rating distribution by dimension (1 = low, 4 = high)."),
  H2("4.2 Burnout risk"),
  table(["Burnout level", "Employees", "Share", "Avg engagement", "Attrition rate"], [
    ["Low (0 flags)", "756", "51.4%", "56.7", "9.1%"],
    ["Medium (1 flag)", "588", "40.0%", "57.9", "21.4%"],
    ["High (overtime + poor balance)", "126", "8.6%", "60.1", "33.3%"],
  ], [3000, 1400, 1200, 2000, 1760]),
  gap(),
  P("Only 126 employees (8.6%) meet both burnout conditions, but their attrition rate (33.3%) is more than three times that of the low-risk group (9.1%). Attrition rises steadily with each level, so the simple two-flag rule works as a usable early-warning screen. High-risk employees are concentrated in Research & Development (85 employees) and Sales (39), and mostly travel only rarely (94), so business travel is not what drives their risk."),
  ...fig("fig3_burnout_attrition", 4.9, 3.2 / 5.6, "Figure 3. Attrition rate by burnout risk level."),
  P("Notably, engagement does not fall with burnout risk. High-risk employees score slightly higher (60.1) than low-risk employees (56.7). Overtime staff appear to remain involved with their work even while they are at higher risk of leaving. Engagement scores therefore cannot be relied on alone to detect burnout: they measure a different thing from workload strain."),
  H2("4.3 Workload and stress"),
  table(["Driver", "Group", "Employees", "Avg engagement", "Attrition"], [
    ["Overtime", "No", "1,054", "56.6", "10.4%"],
    ["", "Yes", "416", "59.5", "30.5%"],
    ["Travel", "Non-travel", "150", "57.8", "8.0%"],
    ["", "Rarely", "1,043", "57.2", "15.0%"],
    ["", "Frequently", "277", "58.3", "24.9%"],
    ["Commute", "Short (<= 5 km)", "632", "57.4", "13.8%"],
    ["", "Medium (6-15 km)", "509", "57.3", "16.1%"],
    ["", "Long (> 15 km)", "329", "57.8", "20.7%"],
  ], [1700, 2400, 1500, 1900, 1860]),
  gap(),
  P("**Overtime** is the dominant workload factor. Overtime staff are 28.3% of employees but account for 53.6% of all leavers. Their engagement is slightly higher, not lower (59.5 vs 56.6, p = 0.003), so overtime looks like a strain that people carry while remaining committed, until they leave. Contrary to expectation, overtime employees are no more likely to report poor work-life balance (30.3% vs 28.3% rate 1 or 2)."),
  P("**Travel** shows no engagement difference (ANOVA p = 0.57), but attrition rises from 8.0% for non-travellers to 24.9% for frequent travellers. Travel and overtime compound: frequent travellers working overtime have a 41.9% attrition rate (n = 86), against 4.3% for non-travellers without overtime. **Commute distance** has no relationship with engagement (p = 0.90) and only a modest relationship with attrition (13.8% short vs 20.7% long)."),
  P("The Workload Stress Indicator captures this pattern: it averages 57.8 for employees who left and 38.1 for those who stayed. Overtime staff average 78.1 against 26.8 for everyone else."),
  H2("4.4 Role and career stage"),
  table(["Job role", "Employees", "Engagement", "High burnout", "Attrition"], [
    ["Research Director", "80", "55.5", "8.8%", "2.5%"],
    ["Sales Representative", "83", "56.0", "7.2%", "39.8%"],
    ["Laboratory Technician", "259", "56.6", "9.3%", "23.9%"],
    ["Human Resources", "52", "56.9", "3.8%", "23.1%"],
    ["Sales Executive", "326", "57.0", "8.9%", "17.5%"],
    ["Healthcare Representative", "131", "58.2", "6.1%", "6.9%"],
    ["Research Scientist", "292", "58.4", "11.0%", "16.1%"],
    ["Manufacturing Director", "145", "58.4", "7.6%", "6.9%"],
    ["Manager", "102", "58.8", "6.9%", "4.9%"],
  ], [3000, 1400, 1600, 1700, 1660]),
  gap(),
  ...fig("fig5_roles", 5.6, 3.6 / 6.4, "Figure 4. Average Engagement Index by job role."),
  P("Engagement varies by only about 3 points across roles (55.5 to 58.8), so role is a weak guide to who is disengaged. Role matters much more for attrition and burnout: **Sales Representatives** leave at 39.8%, **Laboratory Technicians** at 23.9%, and **Research Scientists** carry the highest high-burnout share (11.0%). Research Directors, Managers and Manufacturing Directors are stable (attrition 2.5% to 6.9%)."),
  P("**Career stage shows no link to engagement.** None of the correlations with engagement is significant: years at company (r = 0.002), years in current role (r = 0.003), years since last promotion (r = 0.008), job level (r = 0.007). Stagnant employees score the same as everyone else (57.5 vs 57.4, p = 0.90) and are not more likely to have left (12.3% vs 17.0%). We therefore **find no evidence of stagnation-linked disengagement** in this dataset. Career stage does relate to attrition, but not through engagement: entry-level (Level 1) employees leave at 26.3% and employees in their first two years at 29.8%, compared with 4.7% at Level 4 and 6.7% for 11 to 20 year tenure."),
  H2("4.5 Engagement and attrition (context)"),
  P("Employees who left scored **50.4** on the Engagement Index against **58.8** for those who stayed, a difference of 8.4 points (Welch t = -6.47, p < 0.001, Cohen's d = 0.48, a medium effect). Leavers rated every dimension lower, with the largest gaps in job satisfaction (2.47 vs 2.78), environment satisfaction (2.46 vs 2.77) and job involvement (2.52 vs 2.77)."),
  ...fig("fig6_stayed_left", 5.6, 3.5 / 6.6, "Figure 5. Average ratings of employees who stayed and who left."),
  P("Attrition falls steadily as engagement rises: 25.5% in the lowest engagement group against 10.2% in the highest. Combining signals sharpens the picture considerably. Engaged employees without overtime leave at 7.0%. Low-engagement employees who also work overtime leave at **46.1%** (n = 115), more than six times as often."),
  ...fig("fig4_eng_ot_attrition", 5.6, 3.3 / 6.4, "Figure 6. Attrition by engagement level and overtime (low engagement = index below 50)."),
  P("Work-life balance also matters at the extreme: employees rating it 1 (n = 80) leave at 31.2%, while ratings of 2 to 4 sit between 14.2% and 17.6%."),
  H2("4.6 Priority intervention areas"),
  P("Segments (department x role x overtime, at least 15 employees) are ranked by a priority score: 50% low-engagement share, 30% high-burnout share and 20% attrition rate. The same ranking powers the Manager Action Panel in the dashboard."),
  ...fig("fig8_priority", 5.6, 3.3 / 6.6, "Figure 7. Highest-priority segments."),
  P("Overtime segments fill the top five places. **Laboratory Technicians on overtime** (n = 62) rank first: 41.9% are low-engagement, 38.7% are high burnout risk and 50.0% have left. **Sales Representatives on overtime** (n = 24) have the highest attrition of any segment (66.7%), although the group is small. **Research Scientists on overtime** (n = 97) combine 44.3% low engagement with 34.0% attrition."),

  H1("5. Recommendations"),
  N("**Manage overtime as the first lever.** Overtime is where risk concentrates. Set a soft cap on sustained overtime, track it monthly by team, and require manager review when someone exceeds it for consecutive months. Begin with Laboratory Technicians, Research Scientists and Sales roles.", "n2"),
  N("**Use the two-signal alert.** Flag employees who have both low engagement (below 50) and overtime for a manager conversation within 30 days. This group is small (115 people) and has a 46% attrition rate, so outreach is affordable and well targeted.", "n2"),
  N("**Rotate and cap frequent travel.** Frequent travel plus overtime yields 41.9% attrition. Rotate travel duties, guarantee recovery days after trips, and avoid combining heavy travel with overtime for the same person.", "n2"),
  N("**Protect early-career staff.** Attrition is highest in the first two years (29.8%) and at entry level (26.3%). Introduce structured onboarding check-ins at 3, 6 and 12 months and clear progression paths for Level 1 roles.", "n2"),
  N("**Address Sales Representative retention specifically.** At 39.8% attrition this is the most at-risk role. Review workload, targets and pay progression with the team before they leave, not after.", "n2"),
  N("**Measure engagement directly and often.** Because engagement is flat across HR record fields, it cannot be inferred. Run a short pulse survey each quarter using the four engagement items and track the Engagement Index by team in the dashboard.", "n2"),
  N("**Support managers with the dashboard.** Give managers the Manager Action Panel with filters for department, role, overtime, tenure and an adjustable engagement threshold, and pair it with guidance on what to do when an alert appears.", "n2"),

  H1("6. Limitations"),
  B("**The dataset is a single snapshot.** Attrition is observed alongside the survey, not after it. The findings show association, and we cannot show that low engagement causes exits."),
  B("**The engagement items are almost uncorrelated** (pairwise r between -0.02 and 0.03). The Engagement Index is therefore a policy-defined composite, not a validated psychometric scale. Its components should also be monitored individually, and the equal weights are an assumption."),
  B("**Engagement does not track burnout in these data.** Overtime staff report slightly higher engagement. The Burnout Risk Score (workload based) and Engagement Index (attitude based) measure different things and should be used together."),
  B("**Some segments are small.** Results for Sales Representatives on overtime (n = 24) and Level 4 and 5 staff should be read as indicative."),
  B("**Index thresholds are analytical choices.** The stagnation definition (4+ years), commute bands, burnout flags and priority weights are reasonable defaults and can be changed in the analytics module."),
  B("**Weak career-stage signals may reflect the data.** The lack of any relationship between engagement and tenure, level or promotion history is unusual for real organisations and worth checking against the survey collection process."),

  H1("7. Conclusion"),
  P("Attrition can be anticipated. Employees who work overtime, especially those who are also less engaged or travel frequently, leave at far higher rates, and a small, identifiable group carries most of the risk. Because engagement cannot be read off HR records, Palo Alto Networks should combine direct engagement measurement with workload monitoring, act on the two-signal alert, and focus first on overtime-heavy technical and sales roles. The accompanying dashboard makes these diagnostics available to managers in near real time."),

  H1("Appendix A. Reproducing the analysis"),
  B("**analytics.py** contains validation, all KPI definitions and the segment logic."),
  B("**app.py** is the Streamlit dashboard. Run with: pip install -r requirements.txt, then streamlit run app.py."),
  B("**make_charts.py** regenerates every figure in this paper from the same analytics module."),
  B("The dashboard provides filters for department, job role, overtime, engagement threshold and tenure range, and four modules: Engagement Health, Burnout Risk, Role and Career Stage, and Manager Action Panel."),
];

// =========================================================== EXECUTIVE SUMMARY
const stat = (num, lab) => new TableCell({width: {size: 3120, type: WidthType.DXA}, borders: {top: bd, bottom: bd, left: bd, right: bd},
  shading: {fill: "F3F7FD", type: ShadingType.CLEAR, color: "auto"}, margins: {top: 100, bottom: 100, left: 120, right: 120},
  children: [new Paragraph({alignment: AlignmentType.CENTER, children: [new TextRun({text: num, bold: true, size: 40, font: F, color: "1F3A5F"})]}),
    new Paragraph({alignment: AlignmentType.CENTER, children: [new TextRun({text: lab, size: 17, font: F, color: "52514E"})]})]});
const exec = [
  new Paragraph({spacing: {after: 60}, children: [new TextRun({text: "EXECUTIVE SUMMARY", bold: true, size: 20, font: F, color: "2A78D6"})]}),
  new Paragraph({spacing: {after: 80}, children: [new TextRun({text: "Employee Engagement, Satisfaction and Burnout at Palo Alto Networks", bold: true, size: 34, font: F, color: "1F3A5F"})]}),
  new Paragraph({border: {bottom: {style: BorderStyle.SINGLE, size: 8, color: "2A78D6", space: 4}}, spacing: {after: 160}, children: []}),
  H2("Purpose"),
  P("This assessment looks at whether employee well-being data can warn an organisation that staff are at risk of leaving, while there is still time to act. It analyses survey and HR records for 1,470 employees."),
  H2("Headline results"),
  new Table({width: {size: W, type: WidthType.DXA}, columnWidths: [3120, 3120, 3120], rows: [new TableRow({children: [
    stat("54%", "of leavers worked overtime, though only 28% of staff do"),
    stat("46%", "attrition among low-engagement staff who also work overtime"),
    stat("33%", "attrition in the small high-burnout group, against 9% in the low-risk group")]})]}),
  gap(),
  H2("What we found"),
  B("**Overtime is the clearest warning sign.** Staff who work overtime leave three times as often (30.5% vs 10.4%). Their engagement is not lower, so the risk is easy to miss in a survey."),
  B("**Low engagement also signals exit.** People who left scored noticeably lower on engagement (50.4 vs 58.8 out of 100), and attrition is 2.5 times higher in the least engaged quarter of staff."),
  B("**The signals compound.** Low engagement combined with overtime marks a group of 115 people, nearly half of whom have left. Frequent business travel on top of overtime pushes attrition above 40%."),
  B("**Risk is concentrated.** Laboratory Technicians, Research Scientists and Sales staff on overtime rank highest. Sales Representatives have the highest attrition of any role (39.8%). Staff in their first two years leave at nearly 30%."),
  B("**Engagement cannot be guessed from HR records.** It is similar across roles, levels, tenure, travel and commute, so it needs to be measured directly."),
  H2("Recommended actions"),
  N("Set and monitor a limit on sustained overtime, starting with technical and sales teams.", "n3"),
  N("Trigger a manager conversation within 30 days for anyone with both low engagement and overtime.", "n3"),
  N("Rotate frequent travel and avoid pairing it with overtime for the same person.", "n3"),
  N("Strengthen onboarding and progression support in the first two years and for entry-level staff.", "n3"),
  N("Run a short quarterly engagement pulse survey and review results by team.", "n3"),
  N("Give managers the live dashboard, which flags low-engagement staff and ranks priority areas.", "n3"),
  H2("Caveats"),
  P("These results describe associations at a single point in time and do not prove that overtime or low engagement causes people to leave. Some groups, such as Sales Representatives on overtime (24 people), are small. The engagement measure is a composite of four survey questions that vary independently, so it should be used alongside its individual components. The full method, figures and limitations are in the accompanying research paper."),
];

const mk = (children, ftxt, pg = page) => new Document({styles, numbering, sections: [{properties: {page: pg}, footers: {default: footer(ftxt)}, children}]});
Promise.all([
  Packer.toBuffer(mk(paper, "Employee Engagement & Burnout Diagnostic | Research Paper")).then(b => fs.writeFileSync("Research_Paper.docx", b)),
  Packer.toBuffer(mk(exec, "Executive Summary | Employee Engagement & Burnout Diagnostic", {size: page.size, margin: {top: 1000, right: 1300, bottom: 1000, left: 1300}})).then(b => fs.writeFileSync("Executive_Summary.docx", b)),
]).then(() => console.log("built"));
