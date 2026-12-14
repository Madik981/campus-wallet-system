# Campus Wallet final work log

The Endterm baseline is recorded under endterm-pre-defense. The original implementation came from the CSS4004 Part C lab. The final work below was performed by OpenAI Codex at Madi Kenzhebayev's request. The student supplied the project, course requirements, identity and scope. The live demonstration and individual defense are the student's responsibility. No claims of manual execution or prior work dates are made.

## 14 December 2026, UTC+05

- 16:55. Reopened the two Endterm volumes. The old catalogue contained four verified jobs. Added yb2 and yb3 in sequence. See endterm-baseline.txt, second-node.txt and third-node.txt.
- Corrected the HTTP replay contract and rejected changed payloads. Added assertions for balances and receipt identity. Scoped claims to a run and checked the attempt when completing or failing a lease.
- Added a local verification client for real HTTP, SQL and S3 checks and a PowerShell reproduction guide.
- 16:58–16:59. The three-node cluster reported RF3. A 25.00 transfer returned the original UUID on retry. Both same-key and distinct-key races posted once. Verified the original, backup and restored bytes for a receipt and a fresh ordinary upload.
- 16:59. Stopped worker-1 mid-job. Worker-2 reclaimed attempt 2 about 0.89 seconds after expiry and verified the bytes. Captured raw responses and master UI pages with the local Chrome screenshot CLI. Added a Git attribute to preserve downloaded JSON bytes on Windows.
- 17:00–17:04. Observed the transfers tablet move from yb2 to yb1. Compared the 90 probe keys against YSQL, then made a separate 30-second control request. After cluster recovery, stopped two nodes and matched both timeout keys after recovery. Ran all six integration tests.
- 17:04–17:06. Deployed local final-release from a detached clean checkout. Verified survival across Compose down/up, then forced an exception after inserting a pending receipt in a separate Python process. All 15 accounts stayed unchanged. Ran 50 requests per level with 1, 5 and 10 clients. Measured 251 transfers and 502 ledger entries at the end.
- Prepared the seven-page report and twelve-slide presentation. Checked the rendered pages in Word and slides in PowerPoint. Edited and reopened a separate chart test copy. Verified the speaker notes and the deployed commit in both deliverables.
- Added DEMO_RU.md for the live defense. Rechecked the original payment with an HTTP replay, byte comparison and cluster audit. All three tablet servers were alive. The local release tag identifies the deployed code. The later evidence and documentation commits stay on main. Nothing was pushed.
- At Madi's request, Codex replaced screenshots 01–03 with captures of actual PowerShell windows running the commands from standard input. The API health check and original receipt came from the restarted local service. The recovery window reads the saved ordinary.jsonl log for the same file and hashes. The original deletion experiment was not repeated. The Raft screenshots and measurement logs remain unchanged.


## 14 December 2026 · corrective run CWFB-MADI-RUN03 (UTC+05:00)

Madi requested a fresh review against D3 and corrections to the issues found. OpenAI Codex made the changes below on the local machine. The RUN02 entry above records the earlier release. No extra work sessions or individual contributions are inferred from commit counts.

| Time | Work by Codex | Verification |
|---|---|---|
| 22:23 | Handled absent MinIO objects and checked all three downloads. Restricted account precision and returned the database value. Added readiness checks and scoped reads. | fb32232, e7943f0, a5af00c |
| 22:24–22:26 | Repeated wallet, race, receipt and file checks on the existing three-node deployment. Stopped worker-1 during a claim. | Worker-2 verified attempt 2 after 26.879 seconds. Both MinIO and the API reported 404 for the deleted original. |
| 22:27–22:31 | Checked a write with yb2 stopped. Stopped yb3 during the stream. After recovery, stopped yb2 and yb3 together and checked client keys against SQL. | 90 and 2 distinct rows after recovery. Seven tests passed with two botocore warnings. |
| 22:31–22:33 | Recreated containers, compared snapshots, ran smoke checks, forced rollback and measured three load levels. Rebuilt each receipt independently. | [Evidence](evidence/final/CWFB-MADI-RUN03/) in ade4141. All 256 backups matched. |
| After measurement | Updated the report, slides, actual PowerShell captures, MinIO demonstration and release instructions. Verified an editable chart on a copy. | 38f0189, DEMO_RU.md, FINAL_GUIDE_RU.md and README.md. |

The local final-release tag packages this run and the tested sources together. The earlier tag and branch are preserved in a separate offline RUN02 bundle. GitHub was left unchanged. The demonstration and viva require the student's own live performance.

For future personal work, record the actual date, task, individual change, result and commit or evidence path here. Keep assistance attribution with each entry.
