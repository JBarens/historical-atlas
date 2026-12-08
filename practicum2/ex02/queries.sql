-- Q1
SELECT
  house,
  COUNT(doc_id) AS n
FROM
  speeches
GROUP BY
  house;

-- Q2
SELECT
  speaker,
  SUM(words) AS total_words
FROM
  speeches
  INNER JOIN speech_cases ON speeches.doc_id = speech_cases.doc_id
WHERE
  case_name = 'mosul'
GROUP BY
  speaker
ORDER BY
  total_words DESC
LIMIT
  5;

-- Q3
SELECT
  MIN(date) AS first_date,
  MAX(date) AS last_date,
  COUNT(DISTINCT debate_title) AS n_debates,
  case_name
FROM
  speeches
  INNER JOIN speech_cases ON speeches.doc_id = speech_cases.doc_id
GROUP BY
  case_name
ORDER BY
  first_date ASC;

-- Q4
SELECT
  speaker
FROM
  speeches
  INNER JOIN speech_cases ON speeches.doc_id = speech_cases.doc_id
WHERE
  case_name = 'mosul'
  OR case_name = 'vilna'
GROUP BY
  speaker
HAVING
  COUNT(DISTINCT case_name) = 2
ORDER BY
  speaker;

-- Q5
SELECT
  strftime ('%Y', date) AS year,
  COUNT(debate_title) as n
FROM
  speeches
  LEFT JOIN speech_cases ON speeches.doc_id = speech_cases.doc_id
WHERE
  case_name IS NULL
GROUP BY
  year;
