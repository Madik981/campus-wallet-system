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
