# Ticket 006 operator verification and closure

On December 8, 2026, the owner reported actual operator tests on the approved S012B soft-blue Windows desktop candidate. This is an operator attestation, not automation, inference from test results, or independent observation of manual runs.

Candidate: S012B source/build snapshot on feature/local-development-batch based on 85af2efcd667093ecc60e2f55d80f21620d8afd2. The source files are identified by their per-file hashes in metadata.json; the tested build was offered at dist/GuideMe/GuideMe.exe, SHA-256 ad11c823d952a810d636737550254ddd78aed05698c85113153519d5ebcb7df0. The local closure commit stores the exact candidate sources and this record. Dot independently verified the package and source hashes. The owner identified the candidate as S012B and did not independently report a hash.

Reference machine observed by Dot: Windows 11 25H2 build 26200.10075 and culture en-IN. S012B automated capture environment recorded 1920 x 1080 physical display at 125% Windows DPI, Python 3.11.9 and Qt 6.10.2. Operator explicitly verified 200% app text; actual OS DPI during operator execution, contrast theme name and Narrator version were not separately reported.

| Operator-performed check | Reported result |
| --- | --- |
| Physical keyboard navigation and focus | PASS |
| English language review | PASS |
| Hindi language review | PASS |
| Marathi language review | PASS |
| Windows Narrator | PASS |
| 200% app text scaling | PASS |
| Windows contrast theme | PASS |

Issues reported by operator: none. Visual approval is recorded separately. No additional visual iteration was performed.

Dot acceptance: the approved native Home, text/language and focus behaviors meet Ticket 006 in combination with the independent Windows Qt and package evidence. Repeat and guided-session controls retain their existing conditional behavior; no claim is made here that live lessons, Adaptive AI, or speech are available. The prior intermittent Win32 failures remain in the historical S012A and S012B evidence; the final isolated S012B rerun passed without a source change.

Ticket 006 complete. Tickets 002 and 021 remain mandatory release gates. Ticket 008 awaits 002; Ticket 012 awaits 008. Ticket 013 is the next eligible Adaptive AI prerequisite. No publication is authorized.
