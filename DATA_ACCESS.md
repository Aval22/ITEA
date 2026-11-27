# Data access

**Code** is open (AGPL-3.0-or-later, `LICENSE`). `itea fetch` downloads O\*NET
and the BLS crosswalks; ESCO v1.2.1 must be downloaded separately from the ESCO
portal. The grading code that produced the task-level outputs is in
`src/itea/grading/` and `scripts/grading/`; a single command that rebuilds
release 4.2 end to end is not yet provided (`itea build-eu` rebuilds the
v4.0 tables).

**Full task-level outputs** of release 4.2.1 and later (for example the
18,838 task grades on O\*NET 31.0, the semantic and structural layers, and the
task–ESCO links) are **available on request**:

- **Zenodo:** request access to the restricted files of the dataset record
  [10.5281/zenodo.24587749](https://doi.org/10.5281/zenodo.24587749)
  (software record of release 4.2.1: 10.5281/zenodo.24587278).
- **Email:** aval@epistemica.eu, stating who you are and what you will use
  the data for.

Access is granted free of charge for research, teaching and public-policy
work. Commercial use requires written permission (`LICENSE-DATA`, CC BY-NC 4.0).

**Response time.** Requests for non-commercial use are answered within
**10 working days**. Editors and reviewers assessing a manuscript that uses
ITEA are given access on request, free of charge and without conditions
beyond confidentiality of the review.

**In this repository** you find:

- aggregated results (occupations, ISCO-08 groups);
- validation summaries;
- the crosswalks;
- a random **sample** of the task grades, used by the documentation and
  examples: `v4.0/outputs/grading_onet31/task_grades_v42_sample.csv`
  (500 tasks, seed 20261127).

Release 4.2.0 and earlier, including their task-level files, remain available
on Zenodo under the licences they were published with.
