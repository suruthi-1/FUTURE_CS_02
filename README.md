# 🎣 Phishing Email Detection & Awareness Report

![Task](https://img.shields.io/badge/Future%20Interns-Cyber%20Security%20Task%202-blue)
![Focus](https://img.shields.io/badge/Focus-Phishing%20Analysis%20%26%20Awareness-informational)
![License](https://img.shields.io/badge/License-MIT-green)



## Table of contents

- [Overview](#overview)
- [Key findings](#key-findings)
- [Repository structure](#repository-structure)
- [Tools used](#tools-used)
- [Analysis approach](#analysis-approach)
- [Results summary](#results-summary)
- [Skills demonstrated](#skills-demonstrated)
- [Notes and limitations](#notes-and-limitations)
- [Credits and disclaimer](#credits-and-disclaimer)
- [License](#license)

## Overview

Phishing is one of the most common and costly attacks that businesses face, and most successful attacks happen because people cannot recognize a fake email. This project analyzes five phishing and suspicious email samples, plus one illustrative safe example, the way a security analyst would. For each email it:

- identifies the phishing indicators
- classifies the risk as **Safe**, **Suspicious** or **Phishing**
- explains the attack in simple, non-technical language

The report also gives prevention tips and a Do's and Don'ts list that employees can use every day.

This is security education and analysis only. No attachments were opened, no links were clicked, and no attack tools were used.

## Key findings

- Four of the five analyzed emails were rated **Phishing** and one **Suspicious**.
- Failed email authentication (SPF, DKIM, DMARC) was a strong warning sign in the emails where headers were available.
- Common indicators: mismatched sender and brand, look-alike domains, links that differ from the visible text, urgent or threatening language, generic greetings, and attachment or login bait.
- Passing SPF, DKIM and DMARC does not make an email safe. It only shows who sent it, so the content and links must be checked too.

## Repository structure

```
phishing-email-analysis/
├── README.md
├── LICENSE
├── report/
│   └── Phishing_Detection_Awareness_Report.pdf
└── evidence/
|   ├── email1.txt
|   ├── email2.txt
|   ├── email3.txt
|   ├── email4.txt
|   ├── email5.txt
|   ├── email6_illustrative.txt
|   └── header_okx.png
└── dashboard/
    ├── email_analysis.py
    ├── requirements.txt
    ├── phishing_dashboard_carousel.pdf
   
```

| Path | Contents |
|---|---|
| `report/` | The full report: executive summary, method, analysis of each email, summary table, how the attack works, prevention tips, Do's and Don'ts, conclusion and an evidence appendix |
| `evidence/` | Email text samples (links defanged) and the header analysis screenshot |

## Tools used

| Tool | Purpose |
|---|---|
| Google Admin Toolbox Messageheader | Read email headers; check SPF, DKIM and DMARC results and the delivery route |
| Public sample repositories (study only) | autinerd/phishing-mail-examples and rf-peixoto/phishing_pot on GitHub |
| Web browser | Inspect link addresses by hovering only, never by clicking |
| Notepad | Read email source text and take notes |

## Analysis approach

1. **Collect** the sample and save it as text evidence, with all links defanged (written as `hxxp` and `[.]`).
2. **Check the sender:** does the display name match the real address and the brand?
3. **Analyze the headers:** SPF, DKIM and DMARC results, the route the email took, and any mismatch.
4. **Inspect links and domains:** compare the visible link text with the real destination and look for look-alike domains.
5. **Look for language red flags:** urgency, fear, generic greeting, spelling mistakes.
6. **Classify the risk** as Safe, Suspicious or Phishing, with one line of reasoning.

## Results summary

| # | Email | Type | SPF / DKIM / DMARC | Risk |
|---|---|---|---|---|
| 1 | Account will be locked (task example) | Credential phishing | Not available | Phishing |
| 2 | New fax notification | Fake service alert | Not available (redacted) | Phishing |
| 3 | Voice message | Spoofed internal email | Fail / None / Fail | Phishing |
| 4 | OKX Web3 extension | Fake crypto wallet | None / Fail / None | Phishing |
| 5 | Credit consolidation offer | Unsolicited finance offer | Pass / Pass / Pass | Suspicious |
| 6 | Order shipped (illustrative) | Normal notification | Not applicable | Safe |

## Skills demonstrated

- Email header analysis (SPF, DKIM, DMARC, delivery route)
- Phishing indicator identification and risk classification
- Domain and link inspection, including look-alike and homograph tricks
- Safe handling of malicious samples (defanged links, no clicking, no attachments opened)
- Clear security reporting and employee awareness writing

## Notes and limitations

- Email 1 comes from the task brief and Email 6 was written for comparison. Neither is a real captured email, so no header results are reported for them.
- The headers of Emails 2 and 3 were redacted by the source repository author.
- For Email 4, a shortened copy of the header was used in the analysis tool. The full original is in the evidence folder.
- Links and attachments were not opened, so statements about what a destination does are assessments based on the evidence, not confirmed facts.
- Personal details and tracking tokens were removed from the evidence files.

## Dashboard

A visual summary of the analysis is in the `dashboard/` folder.

- `phishing_dashboard_carousel.pdf`: a 4-page dashboard (ready to share).
- `dashboard.py`: shows the dashboard in the Command Prompt and in your browser.
  Only Python is needed: `cd dashboard` then `python dashboard.py`
- `make_dashboard.py`: creates the PDF again (`pip install -r requirements.txt` first).

## Credits and disclaimer

Sample emails 2 to 5 were taken from public GitHub repositories, [autinerd/phishing-mail-examples](https://github.com/autinerd/phishing-mail-examples) and [rf-peixoto/phishing_pot](https://github.com/rf-peixoto/phishing_pot), and are used for education and study only. They are not claimed as my own work and remain under the terms of their original repositories. The analysis, classification and report are my own.

## License

The original content of this repository (the report and this README) is released under the [MIT License](LICENSE). The third-party sample emails in the `evidence/` folder are not covered by this license.
