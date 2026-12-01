# Sprint workflow

Sprint 1 covers kit inventory, assembly, and standalone LED output. Sprint 2 covers identification, mapping, and error cases. Sprint 3 covers accepted-face hashing, progression review, and final evidence.

Before each sprint, confirm the chosen cards and planned remaining count in Sprint_Tracker.xlsx. Enter a numeric count in Actual Remaining only at the end of a workday. Update the Review sheet from actual feedback. Use the Test Log for bench results and keep media files outside Git.

| Role | Branch | Evidence |
| --- | --- | --- |
| Product Owner | product-owner | User stories, priority and acceptance feedback |
| Scrum Master | scrum-master | Actual burndown data and reviews |
| Developer | developer | Firmware, Python host, tests and implementation notes |

The preparation commits are scaffolding. Put each actual contribution on the matching role branch. Keep the three branches after the final merge to main. Avoid uploading evidence containing participants, datasets or local models.

The local checkout has origin set to https://github.com/tinky-666/ProjectRobot2_2026.git. Check git ls-remote --heads origin before publishing. If the remote already has commits, review its history before merging. For a new remote, push main and then the role branches with git push -u origin main product-owner scrum-master developer. Do not force-push. For each contributor, run a PowerShell transcript during actual version-control work and save a reviewed English-language copy privately for the technical report.

~~~powershell
New-Item -ItemType Directory -Force evidence | Out-Null
Start-Transcript -Path evidence/git-history.txt -Append
git status
git branch -vv
git log --graph --all --decorate --oneline
Stop-Transcript
~~~

Append each person's actual command session. Remove secrets or irrelevant local paths from the copy placed in the report.
