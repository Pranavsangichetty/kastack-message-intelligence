# KaStack Message Intelligence System

## Overview
A local, privacy-aware NLP pipeline for the KaStack AI/ML Engineer Intern assignment.

It:
- processes all messages chronologically;
- classifies messages into six required categories;
- produces confidence and reasons;
- extracts tasks and meetings/events;
- detects and masks sensitive information;
- produces results for the 15 mandatory demo IDs;
- provides a Streamlit dashboard.

## Dataset privacy
Do **not** add the supplied `messages.csv` or `mandatory_demo_ids.csv` to a public GitHub repository.

Keep them in the local working directory when running the notebook/script.

## Classification
The implementation uses transparent deterministic NLP/rule signals. Priority:
1. Sensitive Information
2. Promotional
3. Personal Information
4. Meeting or Event
5. Action Required
6. General Information

The assignment dataset has no answer labels, so the project does not claim supervised accuracy. Confidence is a heuristic signal-strength score, not calibrated probability.

## Task/Event extraction
Only explicit information is extracted:
- title
- description
- date/deadline
- time
- person
- priority
- source message ID

Missing information is `null`.

## Sensitive information
The detector covers OTPs, passwords, PINs, authentication/access tokens, recovery codes, payment cards, bank accounts, identification numbers, private addresses/contact details, and medical/test-result information.

Sensitive values are masked before generated outputs are written.

## AI-tool usage declaration
AI development assistance was used during implementation planning, code structure, documentation, and debugging. The submitted application itself performs local Python processing and does not call an external AI API with raw messages.

Before submission, verify that development-time AI assistance is permitted by the employer and disclose it accurately if requested.

## Install
```bash
pip install -r requirements.txt
```

## Run
Put the two supplied CSV files in the project root, then:

```bash
python run_pipeline.py
```

or open:

```text
KaStack_Message_Intelligence.ipynb
```

## Dashboard
```bash
streamlit run app.py
```

## Generated outputs
- `outputs/classifications.csv`
- `outputs/classifications.json`
- `outputs/tasks_events.json`
- `outputs/sensitive_information.json`
- `outputs/mandatory_demo_results.csv`
- `outputs/summary.json`

## Video demonstration
Show:
1. architecture;
2. dataset schema without sensitive values;
3. all six categories;
4. all 15 mandatory IDs;
5. at least 3 tasks;
6. at least 3 meetings/events;
7. an unresolved/missing-information case;
8. sensitive detection + masking + risk + recommended action;
9. 3 classification decisions with reasons;
10. one uncertain result;
11. one important code section;
12. limitations and improvements.

## Limitations
- No ground-truth labels are supplied.
- Rule-based extraction may miss implicit language.
- Confidence is heuristic.
- Regex sensitive detection can have false positives/negatives.
- A future version could use a locally hosted embedding/model while retaining the privacy layer.
