-- Dataset: Skill Matrix (SUPPLY)
-- Powers: Skill matrix heatmap showing headcount by individual skill, region, and seniority
-- Each employee's skills string is split so every skill gets its own row
-- Skills categorized as Business or Technical for optional filtering/grouping
-- Title: "Skills for Available Talent as of Today"

SELECT
  skill AS skill_category,
  CASE
    WHEN skill IN ('Tax SME', 'Healthcare SME', 'FINS SME', 'Audit SME', 'Accounting SME')
    THEN 'Business'
    ELSE 'Technical'
  END AS skill_type,
  e.region,
  e.seniority_level,
  COUNT(*) AS headcount
FROM financial_services.billable_brilliance.employees_cfo e
LATERAL VIEW EXPLODE(SPLIT(TRIM(BOTH '[]' FROM e.skills), ', ')) AS skill
WHERE e.seniority_level IS NOT NULL
  AND e.employee_type = 'FTE'
GROUP BY skill, e.region, e.seniority_level
ORDER BY skill_type, skill, headcount DESC
