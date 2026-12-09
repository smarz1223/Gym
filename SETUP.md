# Gym Log: setup and handoff

Spec: new app (not a league). Site: gym.redplanetanalytics.com. Repo: smarz1223/gym (suggested).

## Files (keep this folder layout)
- index.html, config.js, exercises.json, CNAME
- scripts/build_exercises.py (runs only in GitHub Actions)
- .github/workflows/refresh-exercises.yml
- apps-script/Code.gs (paste into Google, not served by the site)

## One-time setup (about 15 minutes)
1. **Google Sheet for logs.** Create a new blank Google Sheet named "Gym Log". Extensions > Apps Script. Delete the sample code, paste in apps-script/Code.gs, Save.
2. **Deploy.** Deploy > New deployment > type Web app. Execute as: Me. Who has access: Anyone. Deploy, approve permissions, copy the URL ending in /exec.
3. **GitHub repo.** Create repo "gym" under smarz1223. Drag in everything from the zip (including the .github and scripts folders). Settings > Pages > deploy from main, root.
4. **Action permission.** Settings > Actions > General > Workflow permissions > Read and write.
5. **Custom domain.** Cloudflare DNS: CNAME `gym` to `smarz1223.github.io` (DNS only, same as your other sites). Pages > custom domain gym.redplanetanalytics.com, enable HTTPS.
6. **Connect the app.** Open the site on your phone > Settings > paste the /exec URL > Save and sync. (Or paste it into config.js and re-upload so every device is preset.)

## How it works
- Exercise list: the Action downloads your published Google Sheet daily and rewrites exercises.json (reads the "By Muscle Group" tab, columns H to N). Run it on demand from the Actions tab. Edit the sheet, and the app follows.
- Logs: one row per exercise per day on the "Log" tab of the Gym Log sheet. Editing or deleting in the app updates the sheet.
- Offline: taps save on the phone first and sync when you have signal.

## Notes and trade-offs
- The Apps Script URL has no key (your choice), so anyone who finds the URL could write to the log. It is not listed anywhere public, but treat it as semi-private. A passphrase can be added later.
- Renaming an exercise in your sheet detaches its history (history matches by name).
- Weight is one number per exercise (not per set). Blank means bodyweight.

## What's next
- Optional: weight trend chart per exercise, treadmill tile, Day A/B/C labels.
